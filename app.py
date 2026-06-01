from flask import Flask, abort, send_file
from flask_restful import Api, Resource, reqparse
from werkzeug.datastructures import FileStorage
from PIL import Image, ImageFilter, ImageDraw
from io import BytesIO

def fs2pil(fs):
    fs.stream.seek(0)
    im = Image.open(fs.stream)
    return im

def pil2io(im, type):
    io = BytesIO()
    im.save(io, type)
    io.seek(0)
    return io

app = Flask(__name__)
api = Api(app)

IMAGE_TYPES = {
    "image/png": "PNG",
    "image/jpeg": "JPEG",
    "image/gif": "GIF",
    "image/webp": "WEBP"
}

class ImageResizer(Resource):
    def post(self):
        parse = reqparse.RequestParser()
        parse.add_argument("image", type=FileStorage, location="files")
        parse.add_argument("width", type=int, location="form")
        parse.add_argument("height", type=int, location="form")
        args = parse.parse_args()
        image = args["image"]
        width = args["width"]
        height = args["height"]
        if image.content_type not in IMAGE_TYPES:
            abort(422)
        im = fs2pil(image)
        im = im.resize((width, height))
        imio = pil2io(im, IMAGE_TYPES[image.content_type])
        return send_file(imio, mimetype=image.content_type)

class GaussianBlur(Resource):
    def post(self):
        parse = reqparse.RequestParser()
        parse.add_argument("image", type=FileStorage, location="files")
        parse.add_argument("radius", type=int, location="form")
        args = parse.parse_args()
        image = args["image"]
        radius = args["radius"]
        if image.content_type not in IMAGE_TYPES:
            abort(422)
        im = fs2pil(image)
        im = im.filter(ImageFilter.GaussianBlur(radius))
        imio = pil2io(im, IMAGE_TYPES[image.content_type])
        return send_file(imio, mimetype=image.content_type)

class ImageCrop(Resource):
    def post(self):
        parse = reqparse.RequestParser()
        parse.add_argument("image", type=FileStorage, location="files")
        args = parse.parse_args()
        image = args["image"]

        if image.content_type not in IMAGE_TYPES:
            abort(422)

        im = fs2pil(image)
        width, height = im.size

        # Crop agar persegi (ambil bagian tengah)
        if width > height:
            left = (width - height) / 2
            upper = 0
            right = left + height
            lower = height
        else:
            top = (height - width) / 2
            left = 0
            right = width
            lower = top + width

        # Crop jadi persegi
        if width != height:
            im_cropped = im.crop((left, upper, right, lower))

        # Resize ke 120x120
        im_resized = im_cropped.resize((120, 120))

        # Buat masker lingkaran
        mask = Image.new("L", (120, 120), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, 120, 120), fill=255)

        # Pastikan gambar RGBA biar bisa transparan di luar lingkaran
        im_resized = im_resized.convert("RGBA")
        im_resized.putalpha(mask)

        # Simpan sebagai PNG (biar transparansinya terjaga)
        imio = pil2io(im_resized, "PNG")
        return send_file(imio, mimetype="image/png")

api.add_resource(ImageResizer, "/image/resize")
api.add_resource(GaussianBlur, "/image/gaussianblur")
api.add_resource(ImageCrop, "/image/crop")

if __name__ == "__main__":
    app.run()
