from PIL import Image, ImageDraw

S = 512
c = S // 2
img = Image.new("RGBA", (S, S), (10, 15, 26, 255))
d = ImageDraw.Draw(img)


def ring(r, w, color):
    d.ellipse([c - r, c - r, c + r, c + r], outline=color, width=w)


ring(230, 14, (0, 229, 255, 255))
ring(180, 8, (0, 170, 210, 255))
ring(120, 4, (0, 229, 255, 160))
d.ellipse([c - 40, c - 40, c + 40, c + 40], fill=(200, 250, 255, 255))
img.save("assets/jarvis.ico",
         sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("icon saved")