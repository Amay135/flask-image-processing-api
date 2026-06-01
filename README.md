# Flask Image Processing API

REST API berbasis Flask untuk melakukan manipulasi gambar menggunakan Pillow (PIL). API ini mendukung fitur:

- Resize gambar
- Gaussian Blur
- Crop gambar menjadi foto profil lingkaran
- JWT Authentication
- Upload gambar menggunakan multipart/form-data

## Teknologi

- Python
- Flask
- Flask-RESTful
- Flask-JWT-Extended
- Pillow (PIL)
- Werkzeug

---

## Instalasi

### Clone Repository

```bash
git clone https://github.com/username/flask-image-processing-api.git
cd flask-image-processing-api
```

### Buat Virtual Environment

```bash
python -m venv venv
```

Aktifkan virtual environment:

Windows

```bash
venv\Scripts\activate
```

Linux/Mac

```bash
source venv/bin/activate
```

### Install Dependency

```bash
pip install -r requirements.txt
```

---

## Menjalankan Aplikasi

```bash
python app_jwt.py
```

atau

```bash
python app.py
```

atau

```bash
python main.py
```

Server akan berjalan pada:

```text
http://localhost:5000
```

---

## Struktur Project

```text
.
├── app.py
├── app_jwt.py
├── main.py
├── requirements.txt
└── README.md
```

---

## Authentication

### Login

Endpoint:

```http
POST /login
```

Request Body:

```json
{
  "username": "amay",
  "password": "mim"
}
```

Response:

```json
{
  "access_token": "your_jwt_token"
}
```

Gunakan token tersebut pada Header:

```text
Authorization: Bearer <token>
```

---

## API Endpoints

### 1. Resize Image

```http
POST /image/resize
```

Form Data:

| Field | Type | Keterangan |
|---------|---------|---------|
| image | File | File gambar |
| width | Integer | Lebar baru |
| height | Integer | Tinggi baru |

---

### 2. Gaussian Blur

```http
POST /image/gaussianblur
```

Form Data:

| Field | Type | Keterangan |
|---------|---------|---------|
| image | File | File gambar |
| radius | Integer | Radius blur |

---

### 3. Profile Image Crop

Endpoint ini membutuhkan JWT Token.

```http
POST /profile
```

Form Data:

| Field | Type | Keterangan |
|---------|---------|---------|
| image | File | File gambar |

Fitur:

- Crop otomatis ke bentuk persegi
- Resize menjadi 120x120 pixel
- Masking lingkaran
- Output PNG transparan

---

## Format Gambar yang Didukung

- PNG
- JPEG
- GIF
- WEBP

---

## Contoh Menggunakan Postman

### Login

```http
POST http://localhost:5000/login
```

Body → Raw → JSON

```json
{
  "username": "amay",
  "password": "mim"
}
```

---

### Resize Image

```http
POST http://localhost:5000/image/resize
```

Body → form-data

```text
image : file
width : 300
height : 300
```

---

### Gaussian Blur

```http
POST http://localhost:5000/image/gaussianblur
```

Body → form-data

```text
image : file
radius : 5
```

---

### Profile Crop

```http
POST http://localhost:5000/profile
```

Header

```text
Authorization: Bearer <JWT_TOKEN>
```

Body → form-data

```text
image : file
```

---

## Author

Amay - Fullstack Developer
