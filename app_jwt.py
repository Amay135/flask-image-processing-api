from flask import Flask, abort, send_file
from flask_restful import Api, Resource, reqparse
from werkzeug.datastructures import FileStorage
from PIL import Image, ImageDraw
from io import BytesIO
from abc import ABC, abstractmethod
from flask_jwt_extended import JWTManager, create_access_token
from flask_jwt_extended import jwt_required, get_jwt_identity
 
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

app.config["JWT_SECRET_KEY"] = "lala"
jwt = JWTManager(app)

IMAGE_TYPES = {
  "image/png": "PNG",
  "image/jpeg": "JPEG",
  "image/gif": "GIF",
  "image/webp": "WEBP"
}

def login(username, password):
  return username == "amay" and password == "mim"

class Login(Resource):
  def post(self):
    parse = reqparse.RequestParser()
    parse.add_argument("username", type=str, location="json")
    parse.add_argument("password", type=str, location="json")
    args = parse.parse_args()
    username = args["username"]
    password = args["password"]
    if not login(username, password):
      abort(401)
    access_token = create_access_token(identity=username)
    return {"access_token": access_token}

class ImageResource(Resource, ABC):
  def load_from_request(self):
    parse = reqparse.RequestParser()
    parse.add_argument("image", type=FileStorage, location="files")
    args = parse.parse_args()
    image = args["image"]
    if image.content_type not in IMAGE_TYPES:
      abort(422)
    self.image = fs2pil(image)
  def send_as_response(self, content_type):
    imio = pil2io(self.image, IMAGE_TYPES[content_type])
    return send_file(imio, mimetype=content_type)
  @abstractmethod
  def process(self):
    pass
  @jwt_required()
  def post(self):
    self.load_from_request()
    self.process()
    return self.send_as_response("image/png")
 
class ProfileImage(ImageResource):
  def process(self):
    self.image = self.image.convert("RGBA")
    width, height = self.image.size
    if width > height:
      x1, y1 = (width / 2) - (height / 2), 0
      x2, y2 = x1 + height, height
    elif width < height:
      x1, y1 = 0, (height / 2) - (width / 2)
      x2, y2 = width, y1 + width
    if width != height:
      self.image = self.image.crop((x1, y1, x2, y2))
    self.image = self.image.resize((120, 120))
    mask = Image.new("L", (120, 120), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, 120, 120), fill=255)
    self.image.putalpha(mask)

api.add_resource(Login, "/login")
api.add_resource(ProfileImage, "/profile")
 
if __name__ == "__main__":
  app.run()
