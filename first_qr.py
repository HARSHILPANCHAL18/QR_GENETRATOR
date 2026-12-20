
import qrcode

# Information to convert into QR code
data = "Hello! My name is Harshil. "

# Generate QR code
qr = qrcode.make(data)

# Save QR code
qr.save("my_first_qr.png")

print("QR Code generated successfully!")
