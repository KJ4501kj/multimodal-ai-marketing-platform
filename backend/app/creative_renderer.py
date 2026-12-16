import hashlib
import urllib.request
from pathlib import Path
from typing import Dict, List, Tuple
from uuid import uuid4

from PIL import Image, ImageDraw, ImageFont, ImageStat

from app.local_ai import generate_flux_image, generate_marketing_video_frames
from app.prompts import build_image_prompt, get_goal_tone_guidance

try:
    from diffusers.utils import export_to_video
except ImportError:
    export_to_video = None

ASSET_DIR = Path(__file__).resolve().parent.parent / 'generated_assets'
ASSET_DIR.mkdir(parents=True, exist_ok=True)

COLOR_MAP = {
    'navy': '#1e293b',
    'cyan': '#06b6d4',
    'magenta': '#d946ef',
    'white': '#f8fafc',
    'blue': '#2563eb',
    'green': '#22c55e',
    'yellow': '#facc15',
    'red': '#ef4444',
    'black': '#080808',
    'gold': '#d4af37',
    'cream': '#fff7ed',
    'slate': '#475569',
    'purple': '#7c3aed',
    'pink': '#ec4899',
    'orange': '#f97316',
    'brown': '#92400e',
    'rose': '#fb7185',
    'silver': '#cbd5e1',
    'beige': '#f5f5dc',
    'emerald': '#10b981',
}

FONT_URLS = {
    'modern_bold': 'https://github.com/google/fonts/raw/main/ofl/roboto/static/Roboto-Bold.ttf',
    'modern_regular': 'https://github.com/google/fonts/raw/main/ofl/roboto/static/Roboto-Regular.ttf',
    'luxury_bold': 'https://github.com/google/fonts/raw/main/ofl/lora/static/Lora-Bold.ttf',
    'luxury_regular': 'https://github.com/google/fonts/raw/main/ofl/lora/static/Lora-Regular.ttf',
}


def _stable_seed(text: str) -> int:
    digest = hashlib.sha256(text.encode('utf-8', errors='ignore')).hexdigest()
    return int(digest[:8], 16)


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    value = str(hex_color or '').lstrip('#')
    if len(value) != 6:
        return 30, 41, 59
    try:
        return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return 30, 41, 59


def _get_font(style: str, size: int):
    os_font_candidates = {
        'modern_bold': ['arialbd.ttf', 'Arial Bold.ttf', 'DejaVuSans-Bold.ttf'],
        'modern_regular': ['arial.ttf', 'Arial.ttf', 'DejaVuSans.ttf'],
        'luxury_bold': ['georgiab.ttf', 'timesbd.ttf', 'Georgia Bold.ttf', 'DejaVuSerif-Bold.ttf'],
        'luxury_regular': ['georgia.ttf', 'times.ttf', 'Georgia.ttf', 'DejaVuSerif.ttf'],
    }

    for candidate in os_font_candidates.get(style, os_font_candidates['modern_regular']):
        try:
            return ImageFont.truetype(candidate, size=size)
        except IOError:
            continue

    font_file = f'{style}.ttf'
    font_path = ASSET_DIR / font_file

    if not font_path.exists():
        url = FONT_URLS.get(style, FONT_URLS['modern_regular'])
        try:
            print(f'Downloading font: {style}...')
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=3) as response:
                font_path.write_bytes(response.read())
        except Exception as exc:
            print(f'Font download failed: {exc}. Using PIL default font.')
            return ImageFont.load_default()

    try:
        return ImageFont.truetype(str(font_path), size=size)
    except IOError:
        return ImageFont.load_default()


def _campaign_input(campaign: Dict) -> Dict:
    return campaign.get('input') or {}


def _get_dynamic_fonts(font_family: str, tone: str, scale: float):
    family_choice = font_family.lower()
    family = 'luxury' if family_choice in ['luxury', 'elegant'] else 'modern'

    headline_size = 72
    if 'casual' in family_choice or 'funny' in tone:
        headline_size = 74
    if 'professional' in family_choice or 'trustworthy' in tone:
        headline_size = 66
    if 'luxury' in family_choice or 'elegant' in tone:
        headline_size = 64

    headline_font = _get_font(f'{family}_bold', max(26, int(headline_size * scale)))
    body_font = _get_font(f'{family}_regular', max(15, int(24 * scale)))
    brand_font = _get_font(f'{family}_bold', max(14, int(26 * scale)))
    cta_font = _get_font('modern_bold', max(13, int(23 * scale)))

    return headline_font, body_font, brand_font, cta_font


def _pick_colors(palette: List[str]):
    cleaned = [str(color).strip().lower() for color in (palette or []) if str(color).strip()]
    chosen = []
    for item in cleaned:
        if item.startswith('#') and len(item) == 7:
            chosen.append(item)
        else:
            chosen.append(COLOR_MAP.get(item, '#3b82f6'))
    return (chosen + ['#1e293b', '#3b82f6', '#06b6d4', '#f8fafc'])[:4]


def _find_best_text_quadrant(image: Image.Image) -> Tuple[str, str, Tuple[int, int, int, int]]:
    width, height = image.size
    
    # FIX: Top quadrants strictly capped at 48% height to NEVER touch the central product
    quadrants = {
        ('top', 'left'): (0, 0, int(width * 0.60), int(height * 0.48)),
        ('top', 'right'): (int(width * 0.40), 0, width, int(height * 0.48)),
        ('bottom', 'left'): (0, int(height * 0.52), int(width * 0.60), height),
        ('bottom', 'right'): (int(width * 0.40), int(height * 0.52), width, height),
    }

    gray = image.convert('L')
    best_quad = ('top', 'left')
    best_box = quadrants[best_quad]
    min_variance = float('inf')

    for (v_align, h_align), box in quadrants.items():
        variance = ImageStat.Stat(gray.crop(box)).stddev[0]
        adjusted_variance = variance * (1.0 if v_align == 'top' else 1.25)
        
        if adjusted_variance < min_variance:
            min_variance = adjusted_variance
            best_quad = (v_align, h_align)
            best_box = box

    return best_quad[0], best_quad[1], best_box


def _get_luminance(image: Image.Image, box: Tuple[int, int, int, int]) -> float:
    cropped = image.crop(box)
    stat = ImageStat.Stat(cropped)
    r, g, b = stat.mean[:3]
    return 0.299 * r + 0.587 * g + 0.114 * b


def _fallback_background(width: int, height: int, colors: List[str], layout_hint: str) -> Image.Image:
    start = _hex_to_rgb(colors[0])
    end = _hex_to_rgb(colors[3])
    accent = _hex_to_rgb(colors[1])
    second = _hex_to_rgb(colors[2])

    img = Image.new('RGB', (width, height), colors[0])
    draw = ImageDraw.Draw(img, 'RGBA')

    for y in range(height):
        ratio = y / max(1, height - 1)
        r = int(start[0] * (1 - ratio) + end[0] * ratio)
        g = int(start[1] * (1 - ratio) + end[1] * ratio)
        b = int(start[2] * (1 - ratio) + end[2] * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    if 'left side' in layout_hint and 'right' not in layout_hint:
        cx, cy = int(width * 0.28), int(height * 0.60)
    elif 'bottom' in layout_hint:
        cx, cy = int(width * 0.70), int(height * 0.72)
    elif 'centered' in layout_hint:
        cx, cy = int(width * 0.64), int(height * 0.58)
    else:
        cx, cy = int(width * 0.72), int(height * 0.58)

    radius = int(min(width, height) * 0.23)
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=(*accent, 64))
    draw.ellipse((cx - int(radius * 0.58), cy - int(radius * 0.80), cx + int(radius * 0.58), cy + int(radius * 0.80)), fill=(255, 255, 255, 74), outline=(*second, 155), width=3)
    draw.rounded_rectangle((cx - int(radius * 0.40), cy - int(radius * 0.70), cx + int(radius * 0.40), cy + int(radius * 0.70)), radius=int(radius * 0.18), fill=(255, 255, 255, 128), outline=(*accent, 180), width=3)
    draw.ellipse((cx - int(radius * 0.18), cy - int(radius * 0.45), cx + int(radius * 0.18), cy - int(radius * 0.06)), fill=(*second, 150))
    draw.rounded_rectangle((cx - int(radius * 0.26), cy + int(radius * 0.12), cx + int(radius * 0.26), cy + int(radius * 0.45)), radius=int(radius * 0.10), fill=(*accent, 130))

    return img.convert('RGBA')


def _fetch_ai_background(prompt: str, width: int, height: int, style_modifier: str, colors: List[str]) -> Image.Image:
    layout_prompt = (
        f'{prompt}, {style_modifier}, commercial product/lifestyle photography background only, '
        'blank clean negative space, isolated product subject, premium studio lighting, '
        'not a poster, not a flyer, not a banner design, not a UI mockup, '
        'no written words, no typography, no captions, no readable text, no random letters, '
        'no fake logo text, no watermark, no signature'
    )
    try:
        seed = _stable_seed(f'{layout_prompt}-{width}x{height}')
        return generate_flux_image(layout_prompt, width, height, seed=seed).convert('RGBA')
    except Exception as exc:
        print(f'Local image generation failed, using styled fallback: {exc}')
        return _fallback_background(width, height, colors, style_modifier)


def _text_line_height(font) -> int:
    bbox = font.getbbox('Ag')
    return int(max(1, bbox[3] - bbox[1]) * 1.3)


def _wrap_lines(text: str, font, max_width: int, max_lines: int = 4) -> List[str]:
    lines: List[str] = []
    value = ' '.join(str(text or '').replace('\n', ' ').split())
    if not value:
        return lines

    words = value.split()
    current_line: List[str] = []
    for word in words:
        test_line = ' '.join(current_line + [word])
        if font.getlength(test_line) <= max_width:
            current_line.append(word)
            continue

        if current_line:
            lines.append(' '.join(current_line))
            current_line = [word]
        else:
            cut = word
            while cut and font.getlength(cut + '…') > max_width:
                cut = cut[:-1]
            lines.append((cut + '…') if cut else word[:1])
            current_line = []

        if len(lines) >= max_lines:
            break

    if current_line and len(lines) < max_lines:
        lines.append(' '.join(current_line))

    if len(lines) > max_lines:
        lines = lines[:max_lines]

    drawn_words = ' '.join(lines).replace('…', '').split()
    if len(drawn_words) < len(words) and lines:
        last = lines[-1].rstrip('…')
        while last and font.getlength(last + '…') > max_width:
            last = last[:-1].rstrip()
        lines[-1] = (last + '…') if last else '…'

    return lines


def _draw_text_wrapped(draw, xy, text, font, fill, max_width, align='left', line_gap=12, max_lines=4):
    x, y = xy
    lines = _wrap_lines(str(text or ''), font, int(max_width), max_lines=max_lines)
    line_height = _text_line_height(font)

    for line in lines:
        line_width = font.getlength(line)
        
        if align == 'right':
            draw_x = x + (max_width - line_width)
        elif align == 'center':
            draw_x = x + (max_width - line_width) / 2
        else:
            draw_x = x

        light_fills = {'#ffffff', '#f8fafc', '#e5e7eb', '#dbeafe', '#cbd5e1'}
        shadow_color = (0, 0, 0, 160) if str(fill).lower() in light_fills else (255, 255, 255, 140)
        
        draw.text((draw_x + 2, y + 2), line, font=font, fill=shadow_color)
        draw.text((draw_x, y), line, font=font, fill=fill)
        y += line_height + line_gap
    return y


def _draw_cta_button(draw, x: int, y: int, text: str, font, accent_color: str, align: str, max_width: int):
    text = str(text or 'Learn more').strip()[:32]
    if not text:
        return

    text_width = int(font.getlength(text))
    button_h = int(_text_line_height(font) + 26)
    button_w = int(min(max_width, text_width + 48))
    
    button_w = max(button_w, button_h)

    if align == 'left':
        button_x = int(x)
    elif align == 'right':
        button_x = int(x + max_width - button_w)
    else:
        button_x = int(x + (max_width - button_w) / 2)
        
    y_int = int(y)
    safe_radius = max(0, (button_h // 2) - 2)

    draw.rounded_rectangle(
        (button_x, y_int, button_x + button_w, y_int + button_h),
        radius=safe_radius,
        fill=accent_color,
    )
    # Ensure button text color strongly contrasts with the accent color
    button_text_color = '#0f172a' if _get_luminance(Image.new('RGB', (1,1), accent_color), (0,0,1,1)) > 120 else '#ffffff'
    draw.text((button_x + 24, y_int + 11), text, font=font, fill=button_text_color)


def _select_layout(campaign: Dict, width: int, height: int) -> str:
    data = _campaign_input(campaign)
    goal = str(data.get('campaign_goal', '')).lower()
    tone = str(data.get('tone', '')).lower()
    platform = str(data.get('platform', '')).lower()

    if 'email' in platform:
        return 'product on the right side, massive clean headline space on the left, email hero banner feeling'
    if 'lead' in goal:
        return 'product or benefit visual on the right side, massive empty space on the left for lead form style CTA'
    if 'trust' in goal or 'professional' in tone or 'linkedin' in platform:
        return 'product on the right side, calm empty space on the left, structured professional composition'
    if 'discount' in goal or 'offer' in goal:
        return 'product at the bottom right, massive empty space at the top left for offer text, energetic promotional composition'
    if 'launch' in goal or 'new product' in goal:
        return 'product centered slightly right, dramatic reveal lighting, clean empty space at the top left'
    if 'emotional' in tone or 'storytelling' in tone:
        return 'warm lifestyle scene with product on the right side, soft empty wall or sky area on the left'
    if 'funny' in tone or 'casual' in tone:
        return 'playful product scene on the lower right, clean colorful empty space on the upper left'
    return 'product on the right side, massive empty space on the left'


def _layout_text_box(layout: str, width: int, height: int) -> Tuple[str, str, Tuple[int, int, int, int]]:
    layout_lower = layout.lower()

    if 'left side' in layout_lower and 'right side' not in layout_lower:
        h_align = 'right'
        x1, x2 = int(width * 0.38), width
    else:
        h_align = 'left'
        x1, x2 = 0, int(width * 0.66)

    v_align = 'top'
    y1, y2 = 0, int(height * (0.62 if height <= width else 0.56))
    return v_align, h_align, (x1, y1, x2, y2)


def _apply_soft_scrim(image: Image.Image, width: int, height: int, v_align: str, h_align: str, rgb: Tuple[int, int, int]):
    max_alpha = 150  # FIX: Increased opacity of the background fade to guarantee readability
    horizontal_limit = int(width * 0.72)
    vertical_limit = int(height * 0.66)
    overlay = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    pixels = overlay.load()

    if h_align == 'left':
        x_range = range(0, min(width, horizontal_limit))
    else:
        x_range = range(max(0, width - horizontal_limit), width)

    if v_align == 'top':
        y_range = range(0, min(height, vertical_limit))
    else:
        y_range = range(max(0, height - vertical_limit), height)

    for y in y_range:
        if v_align == 'top':
            y_weight = max(0.0, 1.0 - (y / max(1, vertical_limit)))
        else:
            y_weight = max(0.0, 1.0 - ((height - y) / max(1, vertical_limit)))

        for x in x_range:
            if h_align == 'left':
                x_weight = max(0.0, 1.0 - (x / max(1, horizontal_limit)))
            else:
                x_weight = max(0.0, 1.0 - ((width - x) / max(1, horizontal_limit)))

            alpha = int(max_alpha * (x_weight ** 1.35) * (y_weight ** 1.35))
            if alpha > 0:
                pixels[x, y] = (*rgb, alpha)

    image.alpha_composite(overlay)


def _build_render_prompt(campaign: Dict, layout: str, scene: str | None = None) -> str:
    data = _campaign_input(campaign)
    strategy = campaign.get('prompt_strategy', 'Balanced')
    guidance = get_goal_tone_guidance(data)

    base_prompt = build_image_prompt(data, strategy=strategy)
    scene_part = f' Scene/storyboard context for visual mood only: {scene}.' if scene else ''
    return (
        f"Selected Goal must be visually clear: {guidance['goal_value']}. "
        f"Selected Tone must be visually clear: {guidance['tone_value']}. "
        f"{base_prompt} {scene_part} "
        f"Renderer composition instruction: {layout}. "
        f"Goal visual translation: {guidance['goal']['visual_goal']}. "
        f"Tone visual translation: {guidance['tone']['visual_mood']}. "
        f"Create only the product/lifestyle background. Leave all text areas blank."
    )


def _render_asset(width: int, height: int, campaign: Dict, colors: List[str]):
    scale = width / 1080.0
    layout = _select_layout(campaign, width, height)
    image_prompt = _build_render_prompt(campaign, layout)
    image = _fetch_ai_background(image_prompt, width, height, layout, colors)
    draw = ImageDraw.Draw(image, 'RGBA')

    v_align, h_align, text_box = _find_best_text_quadrant(image)
    luminance = _get_luminance(image, text_box)

    # FIX: Overriding the AI text colors based on mathematical luminance logic
    is_bright = luminance > 140
    safe_headline_color = '#0f172a' if is_bright else '#ffffff'
    safe_body_color = '#334155' if is_bright else '#f8fafc'
    scrim_rgb = (255, 255, 255) if is_bright else (10, 15, 28)
    
    _apply_soft_scrim(image, width, height, v_align, h_align, scrim_rgb)

    ai_font_family = str(campaign.get('font_family', 'modern'))
    ai_align = str(campaign.get('text_alignment', h_align)).lower()
    
    # Apply our safe calculated contrast colors
    ai_headline_color = safe_headline_color
    ai_body_color = safe_body_color
    ai_accent_color = str(campaign.get('accent_color', colors[1]))

    input_data = _campaign_input(campaign)
    headline_font, body_font, brand_font, cta_font = _get_dynamic_fonts(ai_font_family, str(input_data.get('tone','')), scale)

    brand_raw = str(input_data.get('brand_name', 'Brand')).strip() or 'Brand'
    brand = '  '.join(brand_raw.upper())
    
    product_name = str(input_data.get('product_name', '')).strip()
    special_offer = str(input_data.get('special_offer', '')).strip()
    
    headline = str(campaign.get('ad_headline', product_name)).strip()[:78]
    
    body_text = str(campaign.get('ad_body', 'Description.')).strip()
    if special_offer and special_offer.lower() not in body_text.lower():
        body_text = f"{body_text} — {special_offer}"
    body = body_text[:170]
    
    cta = str(campaign.get('call_to_action', 'Learn more')).strip()[:34]

    # FIX: Tighter padding ensures elements stick together and avoid hitting the boundaries
    padding = int(48 * scale)
    box_x1, box_y1, box_x2, box_y2 = text_box
    max_w = max(260, (box_x2 - box_x1) - (padding * 2))

    start_x = box_x1 + padding if h_align == 'left' else box_x2 - max_w - padding
    current_y = box_y1 + padding

    _draw_text_wrapped(draw, (start_x, current_y), brand, brand_font, ai_accent_color, max_w, align=ai_align, line_gap=int(8 * scale), max_lines=1)
    current_y += int(38 * scale)

    current_y = _draw_text_wrapped(
        draw, (start_x, current_y), headline, headline_font, ai_headline_color, max_w, align=ai_align, line_gap=int(13 * scale), max_lines=3
    )
    current_y += int(16 * scale)

    current_y = _draw_text_wrapped(
        draw, (start_x, current_y), body, body_font, ai_body_color, max_w, align=ai_align, line_gap=int(9 * scale), max_lines=2
    )
    current_y += int(20 * scale)

    _draw_cta_button(draw, start_x, current_y, cta, cta_font, ai_accent_color, ai_align, max_w)

    return image.convert('RGB')


def _create_video_ltx(campaign: Dict) -> str:
    """Processes multi-scene script prompts sequentially and stiches frame clusters into long-form MP4 files."""
    if export_to_video is None:
        print("Missing video export library dependencies.")
        return ""

    data = _campaign_input(campaign)
    video_prompts = campaign.get('video_generation_prompts') or []
    
    if not video_prompts:
        return ""

    total_duration = data.get('video_duration', 8)
    fps = data.get('video_fps', 12)
    scene_count = len(video_prompts)
    
    duration_per_scene = max(2, total_duration // scene_count)
    
    all_compiled_frames = []
    file_name = f'{uuid4().hex[:8]}_video.mp4'
    output_path = str(ASSET_DIR / file_name)

    print(f"Starting long-form video stitching loop: {scene_count} scenes targeting {total_duration}s total.")

    for idx, prompt_string in enumerate(video_prompts):
        try:
            print(f"Processing scene section chunk [{idx + 1}/{scene_count}]...")
            scene_frames = generate_marketing_video_frames(
                prompt=prompt_string,
                seed=42 + idx,
                target_duration_sec=duration_per_scene,
                fps=fps
            )
            if scene_frames:
                all_compiled_frames.extend(scene_frames)
        except Exception as exc:
            print(f"Error handling scene chunk frame generation pass: {exc}")
            continue

    if not all_compiled_frames:
        print("Compiled frame array queue is empty. Generation failed completely.")
        return ""

    try:
        export_to_video(all_compiled_frames, output_path, fps=fps)
        return file_name
    except Exception as final_exc:
        print(f"Failed compiling frame list matrix out to video asset disk path: {final_exc}")
        return ""


def create_creative_assets(campaign: Dict) -> Dict[str, str]:
    guidance = get_goal_tone_guidance(_campaign_input(campaign))
    palette = campaign.get('color_palette') or guidance['tone'].get('palette') or []
    colors = _pick_colors(palette)
    file_id = uuid4().hex[:8]

    square_name = f'{file_id}_square.png'
    portrait_name = f'{file_id}_portrait.png'

    _render_asset(768, 768, campaign, colors).save(ASSET_DIR / square_name)
    _render_asset(768, 960, campaign, colors).save(ASSET_DIR / portrait_name)
    
    video_name = _create_video_ltx(campaign)

    return {
        'square_ad_url': f'/generated/{square_name}',
        'portrait_post_url': f'/generated/{portrait_name}',
        'video_url': f'/generated/{video_name}' if video_name else None,
    }