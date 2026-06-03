import base64
import numpy as np
import face_recognition
from PIL import Image
import io


# ============================
# BASE64 → RGB IMAGE (SAFE)
# ============================
def base64_to_rgb(base64_string):

    try:

        # remove data:image/jpeg;base64,
        if "," in base64_string:
            base64_string = base64_string.split(",")[1]

        image_bytes = base64.b64decode(base64_string)

        image = Image.open(io.BytesIO(image_bytes))

        image = image.convert("RGB")

        image_np = np.array(image).astype("uint8")

        return image_np

    except Exception as e:

        print("IMAGE CONVERSION ERROR:", e)

        return None


# ============================
# GET FACE ENCODING (STRICT)
# ============================
def get_face_encoding(base64_image):

    try:

        image = base64_to_rgb(base64_image)

        if image is None:
            return "NO_FACE"


        # use HOG model (stable)
        face_locations = face_recognition.face_locations(
            image,
            model="hog"
        )

        print("Faces detected:", len(face_locations))


        # NO FACE
        if len(face_locations) == 0:
            return "NO_FACE"


        # MULTIPLE FACE
        if len(face_locations) > 1:
            return "MULTIPLE"


        # SINGLE FACE → encode
        encodings = face_recognition.face_encodings(
            image,
            face_locations
        )

        if len(encodings) == 0:
            return "NO_FACE"


        return encodings[0]


    except Exception as e:

        print("FACE ENCODING ERROR:", e)

        return "NO_FACE"



# ============================
# COMPARE FACES (STRICT)
# ============================
def compare_faces(stored_encoding, new_base64):

    try:

        new_encoding = get_face_encoding(new_base64)


        # MULTIPLE FACE
        if isinstance(new_encoding, str):

            if new_encoding == "MULTIPLE":
                return "MULTIPLE"

            if new_encoding == "NO_FACE":
                return "NO_FACE"


        # ensure numpy array
        stored_encoding = np.array(stored_encoding)


        # strict tolerance (default 0.6)
        result = face_recognition.compare_faces(
            [stored_encoding],
            new_encoding,
            tolerance=0.5
        )


        if result[0] == True:
            return True
        else:
            return False


    except Exception as e:

        print("FACE COMPARE ERROR:", e)

        return False
