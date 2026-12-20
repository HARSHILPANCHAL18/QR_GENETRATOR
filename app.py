
from flask import Flask, render_template, request
import qrcode
import os
import uuid
import re
from PIL import Image, ImageDraw
from io import BytesIO

app = Flask(__name__)

# Maximum upload size: 3 MB
app.config["MAX_CONTENT_LENGTH"] = 3 * 1024 * 1024

# QR code save karne ka folder
QR_FOLDER = "static/qrcodes"
os.makedirs(QR_FOLDER, exist_ok=True)


@app.route("/", methods=["GET", "POST"])
def home():

    qr_image = None
    error = None
    data = ""

    # Default settings
    qr_color = "#111827"
    bg_color = "#ffffff"
    qr_size = "10"

    if request.method == "POST":

        # Form se data lena
        data = request.form.get("qr_data", "").strip()

        # Customization values
        qr_color = request.form.get("qr_color", "#111827")
        bg_color = request.form.get("bg_color", "#ffffff")
        qr_size = request.form.get("qr_size", "10")

        # Color validation
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", qr_color):
            qr_color = "#111827"

        if not re.fullmatch(r"#[0-9a-fA-F]{6}", bg_color):
            bg_color = "#ffffff"

        # Allowed sizes
        allowed_sizes = ["5", "8", "10", "12", "15"]

        if qr_size not in allowed_sizes:
            qr_size = "10"

        if data:

            try:

                # QR code create karna
                qr = qrcode.QRCode(
                    version=None,
                    error_correction=qrcode.constants.ERROR_CORRECT_H,
                    box_size=int(qr_size),
                    border=4
                )

                qr.add_data(data)
                qr.make(fit=True)

                # Custom colors apply karna
                img = qr.make_image(
                    fill_color=qr_color,
                    back_color=bg_color
                ).convert("RGBA")

                # Uploaded logo lena
                logo_file = request.files.get("logo")

                if logo_file and logo_file.filename:

                    # Allowed file formats
                    allowed_extensions = ["png", "jpg", "jpeg", "webp"]

                    if "." not in logo_file.filename:
                        raise ValueError(
                            "Please upload a valid image file."
                        )

                    extension = logo_file.filename.rsplit(".", 1)[-1].lower()

                    if extension not in allowed_extensions:
                        raise ValueError(
                            "Only PNG, JPG, JPEG and WebP files are allowed."
                        )

                    # Logo image read karna
                    logo_bytes = logo_file.read()

                    if not logo_bytes:
                        raise ValueError("Uploaded logo is empty.")

                    # Image verify karna
                    logo = Image.open(BytesIO(logo_bytes))
                    logo.verify()

                    # Image dobara open karna
                    logo = Image.open(BytesIO(logo_bytes))
                    logo.load()

                    # Actual image format check
                    if logo.format not in ["PNG", "JPEG", "WEBP"]:
                        raise ValueError("Invalid logo image format.")

                    # Image dimensions check
                    if logo.width * logo.height > 16000000:
                        raise ValueError("Logo image is too large.")

                    # Convert image to RGBA
                    logo = logo.convert("RGBA")

                    # QR dimensions
                    qr_width, qr_height = img.size

                    # Logo size
                    logo_box_size = int(qr_width * 0.24)
                    logo_size = int(qr_width * 0.18)

                    # Resize logo
                    logo.thumbnail(
                        (logo_size, logo_size),
                        Image.Resampling.LANCZOS
                    )

                    # Logo ke peeche background
                    logo_background = Image.new(
                        "RGBA",
                        (logo_box_size, logo_box_size),
                        bg_color
                    )

                    # Rounded corners
                    mask = Image.new(
                        "L",
                        (logo_box_size, logo_box_size),
                        0
                    )

                    draw = ImageDraw.Draw(mask)

                    draw.rounded_rectangle(
                        (0, 0, logo_box_size - 1, logo_box_size - 1),
                        radius=12,
                        fill=255
                    )

                    logo_background.putalpha(mask)

                    # Logo ko centre mein place karna
                    logo_x = (logo_box_size - logo.width) // 2
                    logo_y = (logo_box_size - logo.height) // 2

                    logo_background.alpha_composite(
                        logo,
                        (logo_x, logo_y)
                    )

                    # QR code ka centre calculate karna
                    position = (
                        (qr_width - logo_box_size) // 2,
                        (qr_height - logo_box_size) // 2
                    )

                    # QR code par logo add karna
                    img.alpha_composite(
                        logo_background,
                        position
                    )

                # Unique filename
                filename = str(uuid.uuid4()) + ".png"

                # Image save karna
                file_path = os.path.join(QR_FOLDER, filename)

                img.convert("RGB").save(file_path, format="PNG")

                qr_image = "qrcodes/" + filename

            except Exception as e:

                if isinstance(e, ValueError):
                    error = str(e)
                else:
                    print("QR Error:", e)
                    error = "QR code generate nahi ho paya. Please try again."

        else:
            error = "Please enter some text or URL!"

    return render_template(
        "index.html",
        qr_image=qr_image,
        error=error,
        qr_data=data,
        qr_color=qr_color,
        bg_color=bg_color,
        qr_size=qr_size
    )


if __name__ == "__main__":
    app.run(debug=True)
