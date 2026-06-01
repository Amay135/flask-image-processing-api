from flask import Flask, abort, send_file
from flask_restful import Api, Resource, reqparse, abort as abort_restful
from werkzeug.datastructures import FileStorage
from PIL import Image, ImageFilter  # ← Tambahkan ImageFilter
from io import BytesIO

app = Flask(__name__)
api = Api(app)

def fs2pil(fs):
    """Konversi objek FileStorage menjadi objek Pillow Image."""
    fs.stream.seek(0)
    im = Image.open(fs.stream)
    return im

def pil2io(im, tipe):
    """Konversi objek Pillow Image ke BytesIO."""
    imio = BytesIO()
    im.save(imio, format=tipe)
    imio.seek(0)
    return imio  # ← Implementasi lengkap

# Daftar ekstensi gambar yang diizinkan
extensions = {
    "image/png": "png",
    "image/jpeg": "jpeg",
    "image/gif": "gif",
    "image/webp": "webp"
}

class ImageResizerResource(Resource):  # ← Perbaikan: warisi Resource
    def post(self):
        # parsing form data
        parser = reqparse.RequestParser()
        parser.add_argument('image', type=FileStorage, location='files',
                            required=True, help='Image file is required')
        # width & height opsional; jika tidak diberikan gunakan ukuran asli
        parser.add_argument("width", type=int, location="form", required=False)
        parser.add_argument("height", type=int, location="form", required=False)

        args = parser.parse_args()
        image_file = args['image']
        width = args.get('width')
        height = args.get('height')

        # Check image tipe MIME
        if image_file.content_type not in extensions.keys():
            # gunakan abort dari flask‑restful (mendukung argumen message)
            abort_restful(422, message="Unsupported file type. Only PNG, JPEG, GIF, and WebP are allowed.")

        # Baca gambar menjadi Pillow Image
        im = fs2pil(image_file)

        # Jika client mengirim dimensi, ubah ukuran; bila None gunakan ukuran asli
        if width and height:
            im = im.resize((width, height))

        # Simpan ke BytesIO dengan format yang sesuai
        imio = BytesIO()
        im.save(imio, format=extensions[image_file.content_type])
        imio.seek(0)

        # Kirim kembali file yang sudah diproses
        return send_file(imio, mimetype=image_file.content_type)

class GaussianBlur(Resource):  # ← Perbaikan: nama class benar
    def post(self):
        # parsing form data
        parser = reqparse.RequestParser()
        parser.add_argument('image', type=FileStorage, location='files',
                            required=True, help='Image file is required')
        parser.add_argument("radius", type=int, location="form", required=False)

        args = parser.parse_args()
        image_file = args['image']
        radius = args.get('radius')

        # Check image tipe MIME
        if image_file.content_type not in extensions.keys():
            abort_restful(422, message="Unsupported file type. Only PNG, JPEG, GIF, and WebP are allowed.")

        # Baca gambar menjadi Pillow Image
        im = fs2pil(image_file)

        # Jika radius diberi, terapkan blur; jika None, tidak diubah
        if radius:  # ← Ganti dari width/height ke radius
            im = im.filter(ImageFilter.GaussianBlur(radius))

        # Simpan ke BytesIO dengan format yang sesuai
        imio = BytesIO()
        im.save(imio, format=extensions[image_file.content_type])
        imio.seek(0)

        # Kirim kembali file yang sudah diproses
        return send_file(imio, mimetype=image_file.content_type)

# Tambahkan resource ke API (perbaikan: nama class benar)
api.add_resource(ImageResizerResource, '/image/resize')  # ← Ganti ImageResizer -> ImageResizerResource
api.add_resource(GaussianBlur, '/image/gaussianblur')     # ← Ganti ImageResizer -> GaussianBlur

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
