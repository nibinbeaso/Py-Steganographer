from PIL import Image
import os

def embed_file_in_image(image_path, file_path, output_image_path):
    try:
        with open(file_path, 'rb') as f:
            file_data = f.read()

        with Image.open(image_path) as img:
            img = img.convert("RGB")
            img_data = list(img.getdata())

            if len(file_data) * 8 + 16 > len(img_data) * 3:
                raise ValueError("The file is too large to embed in this image.")

            end_marker = '1111111111111110'  #unique end marker
            binary_file_data = ''.join(format(byte, '08b') for byte in file_data) + end_marker

            img_data_with_file = []
            data_index = 0

            for pixel in img_data:
                new_pixel = list(pixel)
                for i in range(3):
                    if data_index < len(binary_file_data):
                        new_pixel[i] = (new_pixel[i] & ~1) | int(binary_file_data[data_index])
                        data_index += 1
                img_data_with_file.append(tuple(new_pixel))

            img_with_file = Image.new(img.mode, img.size)
            img_with_file.putdata(img_data_with_file)
            img_with_file.save(output_image_path, "PNG")  #to avoid compression artifacts

        print(f"File successfully embedded in {output_image_path}")

    except Exception as e:
        print(f"Error: {e}")

def extract_file_from_image(image_path, output_file_path):
    try:
        with Image.open(image_path) as img:
            img = img.convert("RGB")
            img_data = list(img.getdata())

            binary_file_data = ''
            for pixel in img_data:
                for i in range(3):  #extract from RGB values
                    binary_file_data += str(pixel[i] & 1)

            end_marker = '1111111111111110'
            end_index = binary_file_data.find(end_marker)

            if end_index == -1:
                raise ValueError("End marker not found. Data might be corrupted or missing.")

            binary_file_data = binary_file_data[:end_index]

            byte_array = bytearray()
            for i in range(0, len(binary_file_data), 8):
                byte = binary_file_data[i:i + 8]
                if len(byte) == 8:
                    byte_array.append(int(byte, 2))

            with open(output_file_path, 'wb') as f:
                f.write(byte_array)

        print(f"File successfully extracted to {output_file_path}")

    except Exception as e:
        print(f"Error: {e}")

def main():
    """Main function to handle user input."""
    print("Steganography Tool")
    print("1. Embed a file in an image")
    print("2. Extract a file from an image")
    choice = input("Enter your choice (1 or 2): ").strip()

    if choice == '1':
        image_path = input("Enter the path of the image: ").strip()
        file_path = input("Enter the path of the file to embed: ").strip()
        output_image_path = input("Enter the output image name and path: ").strip()
        embed_file_in_image(image_path, file_path, output_image_path)

    elif choice == '2':
        image_path = input("Enter the path of the image with hidden file: ").strip()
        output_file_path = input("Enter the path for the extracted file: ").strip()
        extract_file_from_image(image_path, output_file_path)

    else:
        print("Invalid choice. Please enter 1 or 2.")

if __name__ == "__main__":
    main()
