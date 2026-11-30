import base64
import io
import os
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import flet as ft


def load_font(size: int, bold: bool = False):
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = (
        [
            os.path.join(here, "fonts", "NotoSans-Bold.ttf"),
            os.path.join(here, "fonts", "DejaVuSans-Bold.ttf"),
            "/system/fonts/Roboto-Bold.ttf",
            "/system/fonts/NotoSansCJK-Bold.ttc",
        ]
        if bold
        else [
            os.path.join(here, "fonts", "NotoSans-Regular.ttf"),
            os.path.join(here, "fonts", "DejaVuSans.ttf"),
            "/system/fonts/Roboto-Regular.ttf",
            "/system/fonts/NotoSansCJK-Regular.ttc",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def wrap_words(draw: ImageDraw.ImageDraw, text: str, font, max_width: float, max_lines: int = 2):
    words = text.split()
    if not words:
        return [""]
    lines = []
    current = words[0]
    for word in words[1:]:
        test = f"{current} {word}"
        if draw.textlength(test, font=font) <= max_width:
            current = test
        else:
            lines.append(current)
            current = word
            if len(lines) == max_lines:
                break
    if len(lines) < max_lines:
        lines.append(current)
    return lines[:max_lines]


def draw_check(draw: ImageDraw.ImageDraw, cx: float, cy: float, color="#FFFFFF", width: int = 2):
    p1 = (cx - 5.5, cy - 0.5)
    p2 = (cx - 1.5, cy + 4.0)
    p3 = (cx + 6.0, cy - 4.5)
    draw.line([p1, p2], fill=color, width=width)
    draw.line([p2, p3], fill=color, width=width)
    draw.ellipse([p1[0] - 0.8, p1[1] - 0.8, p1[0] + 0.8, p1[1] + 0.8], fill=color)
    draw.ellipse([p2[0] - 0.8, p2[1] - 0.8, p2[0] + 0.8, p2[1] + 0.8], fill=color)
    draw.ellipse([p3[0] - 0.8, p3[1] - 0.8, p3[0] + 0.8, p3[1] + 0.8], fill=color)


def main(page: ft.Page):
    gold = "#D4A84F"
    gold_dim = "#8E6F32"
    bg_dark = "#18191C"
    input_bg = "#26282E"
    btn_blue = "#335484"

    page.title = "Drej Panel"
    page.bgcolor = bg_dark
    page.padding = 12
    page.scroll = ft.ScrollMode.AUTO

    selected_image_bytes: bytes | None = None

    order_field = ft.TextField(
        value="1348837206",
        bgcolor=input_bg,
        border_color="#3A3D46",
        color="#F9FAFB",
        text_size=14,
        height=44,
    )
    title_field = ft.TextField(
        value="Sıfır Kutusunda Apple TV 4K 3. Nesil 128 GB Wifi + Ethernet",
        bgcolor=input_bg,
        border_color="#3A3D46",
        color="#F9FAFB",
        text_size=14,
        multiline=True,
        min_lines=2,
        max_lines=3,
    )
    price_field = ft.TextField(
        value="16.000,00 TL",
        bgcolor=input_bg,
        border_color="#3A3D46",
        color="#F9FAFB",
        text_size=14,
        height=44,
    )
    date_field = ft.TextField(
        value=datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
        bgcolor=input_bg,
        border_color="#3A3D46",
        color="#F9FAFB",
        text_size=14,
        height=44,
        expand=True,
    )
    payment_dd = ft.Dropdown(
        value="Param Güvende (Kredi Kartı)",
        bgcolor=input_bg,
        border_color="#3A3D46",
        color="#F9FAFB",
        text_size=14,
        options=[
            ft.dropdown.Option("Param Güvende (Kredi Kartı)"),
            ft.dropdown.Option("Havale / EFT"),
            ft.dropdown.Option("Cüzdan Bakiyesi"),
        ],
    )
    status_dd = ft.Dropdown(
        value="Aktarıldı",
        bgcolor=input_bg,
        border_color="#3A3D46",
        color="#F9FAFB",
        text_size=14,
        options=[
            ft.dropdown.Option("Aktarıldı"),
            ft.dropdown.Option("Onay Bekleniyor"),
            ft.dropdown.Option("Tamamlandı"),
        ],
    )

    thumb_img = ft.Image(width=68, height=48, fit=ft.ImageFit.COVER, border_radius=6)
    thumb_box = ft.Container(
        width=68,
        height=48,
        bgcolor=input_bg,
        border_radius=6,
        alignment=ft.alignment.center,
        content=ft.Text("Görsel", size=12, color="#9CA3AF"),
    )
    preview_img = ft.Image(width=360, fit=ft.ImageFit.CONTAIN, border_radius=8)

    def build_template_image() -> Image.Image:
        bg_page = "#F1F3F5"
        card_bg = "#FFFFFF"
        card_border = "#E4E7EC"
        divider_color = "#EEF1F5"
        bar_blue = "#274B7C"
        btn_blue_img = "#35598A"
        text_dark = "#1F2937"
        text_muted = "#6E7682"
        price_blue = "#224678"
        teal_green = "#0E9876"
        banner_bg = "#EFFAF6"
        banner_border = "#59C2A8"

        img = Image.new("RGB", (540, 960), bg_page)
        d = ImageDraw.Draw(img)

        f_header = load_font(20, bold=True)
        f_small = load_font(13, bold=False)
        f_title = load_font(16, bold=True)
        f_price = load_font(18, bold=True)
        f_body = load_font(15, bold=False)
        f_body_bold = load_font(15, bold=True)
        f_status = load_font(15, bold=True)
        f_btn = load_font(16, bold=True)

        d.rectangle([0, 0, 540, 74], fill=bar_blue)
        d.line([(23, 37), (31, 29)], fill="#FFFFFF", width=2)
        d.line([(23, 37), (31, 45)], fill="#FFFFFF", width=2)
        d.text((46, 25), "şlem Detayları", fill="#FFFFFF", font=f_header)
        for cy in (24, 37, 50):
            d.ellipse([510, cy - 2.5, 515, cy + 2.5], fill="#FFFFFF")

        order_no = (order_field.value or "").strip()
        title_str = (title_field.value or "").strip()
        price_str = (price_field.value or "").strip()
        date_str = (date_field.value or "").strip()
        payment_str = (payment_dd.value or "").strip()
        status_str = (status_dd.value or "").strip()

        d.text((22, 96), f"SPARŞ NO: {order_no}", fill=text_muted, font=f_small)
        d.rounded_rectangle([20, 126, 520, 276], radius=10, fill=card_bg, outline=card_border, width=1)
        if selected_image_bytes:
            prod = Image.open(io.BytesIO(selected_image_bytes)).convert("RGB").resize((112, 112), Image.Resampling.LANCZOS)
            img.paste(prod, (36, 144))
        else:
            d.rounded_rectangle([36, 144, 148, 256], radius=6, fill="#E5E7EB")

        wrapped_title = wrap_words(d, title_str, f_title, max_width=332, max_lines=2)
        y_pos = 144
        for line in wrapped_title:
            d.text((164, y_pos), line, fill=text_dark, font=f_title)
            y_pos += 24
        d.text((164, 224), price_str, fill=price_blue, font=f_price)

        d.rounded_rectangle([20, 296, 520, 632], radius=10, fill=card_bg, outline=card_border, width=1)
        step_y = 344
        xs = [92, 270, 448]
        d.line([(xs[0] - 28, step_y), (xs[2] + 28, step_y)], fill=teal_green, width=2)
        labels = ["Ödeme", "Onay", "Tamamlandı"]
        for idx, cx in enumerate(xs):
            d.ellipse([cx - 14, step_y - 14, cx + 14, step_y + 14], fill=teal_green)
            draw_check(d, cx, step_y, color="#FFFFFF", width=2)
            lw = d.textlength(labels[idx], font=f_small)
            d.text((cx - lw / 2, step_y + 20), labels[idx], fill=teal_green, font=f_small)

        d.rounded_rectangle([38, 404, 502, 454], radius=8, fill=banner_bg, outline=banner_border, width=1)
        draw_check(d, 60, 429, color=teal_green, width=2)
        d.text((78, 419), "Alım işleminiz başarıyla tamamlandı.", fill=teal_green, font=f_body_bold)

        rows = [
            ("şlem Tarihi", date_str, text_dark, f_body_bold, 480),
            ("Ödeme Yöntemi", payment_str, text_dark, f_body_bold, 526),
            ("Durum", status_str, teal_green, f_status, 572),
        ]
        for idx, (label, val, val_color, val_font, ry) in enumerate(rows):
            if idx > 0:
                d.line([(38, ry - 12), (502, ry - 12)], fill=divider_color, width=1)
            d.text((38, ry), label, fill=text_muted, font=f_body)
            vw = d.textlength(val, font=val_font)
            d.text((502 - vw, ry), val, fill=val_color, font=val_font)

        info_1 = "Ödemeniz güvenli havuz hesabındadır. Bizi tercih ettiğiniz için teşekkür"
        info_2 = "ederiz."
        w1 = d.textlength(info_1, font=f_small)
        w2 = d.textlength(info_2, font=f_small)
        d.text(((540 - w1) / 2, 658), info_1, fill=text_muted, font=f_small)
        d.text(((540 - w2) / 2, 679), info_2, fill=text_muted, font=f_small)

        d.rounded_rectangle([16, 882, 524, 944], radius=8, fill=btn_blue_img)
        btn_txt = "SATICIYI DEERLENDR"
        bw = d.textlength(btn_txt, font=f_btn)
        d.text(((540 - bw) / 2, 905), btn_txt, fill="#FFFFFF", font=f_btn)
        return img

    def update_preview(_e=None):
        rendered = build_template_image()
        buf = io.BytesIO()
        rendered.save(buf, format="PNG")
        preview_img.src_base64 = base64.b64encode(buf.getvalue()).decode("ascii")
        page.update()

    def set_now(_e):
        date_field.value = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        update_preview()

    def on_file_picked(e: ft.FilePickerResultEvent):
        nonlocal selected_image_bytes
        if not e.files:
            return
        picked = e.files[0]
        if picked.path and os.path.exists(picked.path):
            with open(picked.path, "rb") as f:
                data = f.read()
            selected_image_bytes = data
            thumb_img.src_base64 = base64.b64encode(data).decode("ascii")
            thumb_box.content = thumb_img
            update_preview()

    def on_save_result(e: ft.FilePickerResultEvent):
        if not e.path:
            return
        rendered = build_template_image()
        rendered.save(e.path, format="PNG")
        page.snack_bar = ft.SnackBar(ft.Text(f"Kaydedildi: {e.path}"), bgcolor="#148F77")
        page.snack_bar.open = True
        page.update()

    file_picker = ft.FilePicker(on_result=on_file_picked)
    save_picker = ft.FilePicker(on_result=on_save_result)
    page.overlay.extend([file_picker, save_picker])

    for ctrl in (order_field, title_field, price_field, date_field):
        ctrl.on_change = update_preview
    payment_dd.on_change = update_preview
    status_dd.on_change = update_preview

    def trigger_save(_e):
        order_no = (order_field.value or "").strip() or "siparis"
        save_picker.save_file(
            dialog_title="Görseli Kaydet",
            file_name=f"DrejPanel_{order_no}.png",
            allowed_extensions=["png"],
        )

    control_panel = ft.Container(
        bgcolor=bg_dark,
        border=ft.border.all(1, gold_dim),
        border_radius=12,
        padding=14,
        content=ft.Column(
            spacing=8,
            controls=[
                ft.Text("Drej Panel", size=24, weight=ft.FontWeight.BOLD, color="#F3F4F6"),
                ft.Text("Kontrol Paneli", size=14, weight=ft.FontWeight.BOLD, color=gold),
                ft.Row(
                    spacing=10,
                    controls=[
                        thumb_box,
                        ft.ElevatedButton(
                            "Görsel Seç",
                            bgcolor=input_bg,
                            color="#F3F4F6",
                            on_click=lambda _: file_picker.pick_files(
                                allow_multiple=False,
                                file_type=ft.FilePickerFileType.IMAGE,
                            ),
                        ),
                    ],
                ),
                ft.Text("Sipariş No", size=12, color="#D1D5DB"),
                order_field,
                ft.Text("lan Başlığı", size=12, color="#D1D5DB"),
                title_field,
                ft.Text("Fiyat", size=12, color="#D1D5DB"),
                price_field,
                ft.Text("şlem Tarihi", size=12, color="#D1D5DB"),
                ft.Row(
                    spacing=8,
                    controls=[
                        date_field,
                        ft.ElevatedButton(
                            "Şimdi",
                            bgcolor=input_bg,
                            color=gold,
                            height=44,
                            on_click=set_now,
                        ),
                    ],
                ),
                ft.Text("Ödeme Yöntemi", size=12, color="#D1D5DB"),
                payment_dd,
                ft.Text("Durum", size=12, color="#D1D5DB"),
                status_dd,
                ft.Container(height=4),
                ft.ElevatedButton(
                    "KAYDET",
                    bgcolor=btn_blue,
                    color="#FFFFFF",
                    height=46,
                    style=ft.ButtonStyle(
                        shape=ft.RoundedRectangleBorder(radius=10),
                        side=ft.BorderSide(1, gold),
                    ),
                    on_click=trigger_save,
                ),
                ft.OutlinedButton(
                    "Resim Olarak Kaydet",
                    style=ft.ButtonStyle(
                        color="#E5E7EB",
                        side=ft.BorderSide(1, gold_dim),
                        shape=ft.RoundedRectangleBorder(radius=8),
                    ),
                    height=38,
                    on_click=trigger_save,
                ),
            ],
        ),
    )

    preview_panel = ft.Container(
        bgcolor=bg_dark,
        border=ft.border.all(1, gold_dim),
        border_radius=12,
        padding=14,
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
            controls=[
                ft.Text("Canlı Önizleme", size=16, weight=ft.FontWeight.BOLD, color="#E5E7EB"),
                preview_img,
            ],
        ),
    )

    page.add(ft.Column(spacing=12, controls=[control_panel, preview_panel]))
    update_preview()


if __name__ == "__main__":
    ft.app(target=main)
