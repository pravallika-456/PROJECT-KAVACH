# stego_utils.py
from PIL import Image
import numpy as np

def to_bin(data):
    """Convert string/bytes to binary representation."""
    if isinstance(data, str):
        return ''.join([format(ord(i), "08b") for i in data])
    elif isinstance(data, bytes) or isinstance(data, np.ndarray):
        return [format(i, "08b") for i in data]
    elif isinstance(data, int) or isinstance(data, np.uint8):
        return format(data, "08b")
    else:
        raise TypeError("Input type not supported")

def encode_image(image, secret_data):
    # Add a delimiter so we know when the message stops
    secret_data += "#####" 
    
    data_index = 0
    binary_secret_data = to_bin(secret_data)
    data_len = len(binary_secret_data)
    
    # Convert image to editable format
    image = image.convert('RGB')
    pixels = np.array(image)
    
    # Flatten pixel array to iterate easily
    flat_pixels = pixels.flatten()
    
    # Modify Least Significant Bits
    for i in range(len(flat_pixels)):
        if data_index >= data_len:
            break
            
        pixel_val = flat_pixels[i]
        bit = int(binary_secret_data[data_index])
        
        # FIX: Use 254 instead of ~1 to prevent "out of bounds" error
        # 254 is 11111110 in binary, which clears the last bit safely
        flat_pixels[i] = (pixel_val & 254) | bit
        data_index += 1
        
    # Reshape and create new image
    new_pixels = flat_pixels.reshape(pixels.shape)
    new_image = Image.fromarray(new_pixels.astype('uint8'), 'RGB')
    return new_image

def decode_image(image):
    image = image.convert('RGB')
    pixels = np.array(image)
    flat_pixels = pixels.flatten()
    
    binary_data = ""
    for pixel in flat_pixels:
        binary_data += str(pixel & 1)
        
    # Split by 8-bits
    all_bytes = [binary_data[i: i+8] for i in range(0, len(binary_data), 8)]
    
    decoded_data = ""
    for byte in all_bytes:
        decoded_data += chr(int(byte, 2))
        if decoded_data[-5:] == "#####": # Check for delimiter
            return decoded_data[:-5]
            
    return "No Message Found"