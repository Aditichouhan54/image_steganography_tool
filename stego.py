from PIL import Image

def text_to_binary(message):
    # 'ord(c)' turns a character into a number (A -> 65)
    # 'format(..., "08b")' turns that number into 8 bits (65 -> 01000001)
    binary_message = ''.join(format(ord(c), '08b') for c in message)
    return binary_message

def binary_to_text(binary_message):
    text = ""
    # Loop through the binary string in chunks of 8
    for i in range(0, len(binary_message), 8):
        byte = binary_message[i:i+8]
        # 'int(byte, 2)' turns base-2 binary back into a normal integer
        # 'chr(...)' turns that integer back into a character
        text += chr(int(byte, 2))
    return text

def hide_message(image_path, secret_text, output_path):
    # 1. Open the image
    image = Image.open(image_path)
    # Convert to RGB to ensure we have Red, Green, Blue channels
    image = image.convert("RGB")
    
    # 2. Add a "Delimiter" to the message
    # This tells the decoder "The message stops here!"
    secret_text += "#####"
    
    # 3. Convert message to binary
    binary_msg = text_to_binary(secret_text)
    msg_len = len(binary_msg)
    
    # 4. Get pixel data
    pixels = image.load()
    width, height = image.size
    
    data_index = 0
    
    # 5. Loop through every pixel (Row by Row)
    for y in range(height):
        for x in range(width):
            # If we have hidden the whole message, stop and save
            if data_index >= msg_len:
                image.save(output_path)
                print("Success! Message hidden in", output_path)
                return

            # Get the RGB values of the current pixel
            r, g, b = pixels[x, y]
            
            # --- MODIFY RED PIXEL ---
            if data_index < msg_len:
                # This math clears the last bit and adds our secret bit
                # 'r & ~1' makes the number even (ends in 0)
                # '| int(...)' adds our secret bit (0 or 1)
                r = (r & ~1) | int(binary_msg[data_index])
                data_index += 1
                
            # --- MODIFY GREEN PIXEL ---
            if data_index < msg_len:
                g = (g & ~1) | int(binary_msg[data_index])
                data_index += 1
                
            # --- MODIFY BLUE PIXEL ---
            if data_index < msg_len:
                b = (b & ~1) | int(binary_msg[data_index])
                data_index += 1
                
            # Update the pixel with new values
            pixels[x, y] = (r, g, b)
    
    # If the loop finishes but data_index is still less than msg_len,
    # the image was too small to hold the message.
    print("Error: Image is too small for this message!")


def reveal_message(image_path):
    image = Image.open(image_path)
    image = image.convert("RGB")
    pixels = image.load()
    
    binary_data = ""
    width, height = image.size
    
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            
            # Extract the last bit (LSB) using bitwise AND (& 1)
            binary_data += str(r & 1)
            binary_data += str(g & 1)
            binary_data += str(b & 1)
            
    # Now we have a massive string of bits. Let's convert them to text.
    # We split by 8 because each char is 8 bits.
    
    all_bytes = [binary_data[i:i+8] for i in range(0, len(binary_data), 8)]
    
    decoded_msg = ""
    for byte in all_bytes:
        decoded_msg += chr(int(byte, 2))
        
        # Check if we found the delimiter "#####"
        if decoded_msg[-5:] == "#####":
            # Return the message without the delimiter
            return decoded_msg[:-5]
            
    return "No hidden message found (or delimiter missing)."

if __name__ == "__main__":
    print(":: Image Steganography Tool ::")
    choice = input("Type '1' to Hide Message, '2' to Reveal: ")
    
    if choice == '1':
        img_path = r"c:\Users\HP\OneDrive\Desktop\Practice\stego_project\cover.png"
        msg = input("Enter the secret message: ")
        output = "secret_image.png"
        hide_message(img_path, msg, output)
        
    elif choice == '2':
        img_path = "secret_image.png"
        secret = reveal_message(img_path)
        print("\n--- DECODED MESSAGE ---")
        print(secret)