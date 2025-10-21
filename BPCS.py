from tkinter import *
from tkinter import filedialog, messagebox
from PIL import Image
import numpy as np

# --- Helper functions ---
def file_to_bin(filepath):
    with open(filepath, "rb") as f:
        data = f.read()
    return ''.join(format(byte, '08b') for byte in data)

def bin_to_file(binary, out_path):
    bytes_list = [binary[i:i+8] for i in range(0, len(binary), 8)]
    with open(out_path, "wb") as f:
        for b in bytes_list:
            if len(b) == 8:
                f.write(bytes([int(b, 2)]))

def text_to_bin(text):
    return ''.join(format(ord(c), '08b') for c in text)

def bin_to_text(binary):
    text = ""
    for i in range(0, len(binary), 8):
        byte = binary[i:i+8]
        if len(byte) == 8:
            text += chr(int(byte, 2))
    return text

# --- Core BPCS hide/extract ---
def hide_data_bpcs(image_path, binary, output_path):
    img = Image.open(image_path).convert('L')  # grayscale for simplicity
    arr = np.array(img)

    binary = binary + "1111111111111110"  # end marker
    flat = arr.flatten()

    i = 0
    for idx, pixel in enumerate(flat):
        for bit in range(4, 8):  # use noisy bit-planes
            if i < len(binary):
                if binary[i] == "1":
                    flat[idx] |= (1 << bit)
                else:
                    flat[idx] &= ~(1 << bit)
                i += 1

    arr2 = flat.reshape(arr.shape)
    out = Image.fromarray(arr2.astype('uint8'))
    out.save(output_path)

def extract_data_bpcs(stego_image):
    img = Image.open(stego_image).convert('L')
    arr = np.array(img)

    flat = arr.flatten()
    binary = ""
    for pixel in flat:
        for bit in range(4, 8):  # read noisy bit-planes
            binary += "1" if (pixel >> bit) & 1 else "0"

    # stop at special end marker
    end_marker = "1111111111111110"
    idx = binary.find(end_marker)
    if idx != -1:
        binary = binary[:idx]

    return binary

# --- GUI Actions ---
def select_image():
    global cover_path
    cover_path = filedialog.askopenfilename(filetypes=[("Image Files","*.png;*.bmp;*.jpg")])
    lbl.config(text=cover_path if cover_path else "No image selected")

def encode_text():
    if not cover_path:
        return messagebox.showerror("Error","Select an image first!")
    text = txt.get("1.0", END).strip()
    if not text:
        return messagebox.showerror("Error","Enter text to hide!")
    out = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Files","*.png")])
    if out:
        hide_data_bpcs(cover_path, text_to_bin(text), out)
        messagebox.showinfo("Success", f"Text hidden in {out}")

def encode_file():
    if not cover_path:
        return messagebox.showerror("Error","Select an image first!")
    file = filedialog.askopenfilename()
    if not file:
        return
    out = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Files","*.png")])
    if out:
        hide_data_bpcs(cover_path, file_to_bin(file), out)
        messagebox.showinfo("Success", f"File hidden in {out}")

def encode_image():
    if not cover_path:
        return messagebox.showerror("Error","Select a cover image first!")
    secret_img = filedialog.askopenfilename(filetypes=[("Image Files","*.png;*.bmp;*.jpg")])
    if not secret_img:
        return
    out = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Files","*.png")])
    if out:
        hide_data_bpcs(cover_path, file_to_bin(secret_img), out)
        messagebox.showinfo("Success", f"Image hidden in {out}")

def decode_text():
    file = filedialog.askopenfilename(filetypes=[("Image Files","*.png;*.bmp;*.jpg")])
    if file:
        binary = extract_data_bpcs(file)
        text = bin_to_text(binary)
        messagebox.showinfo("Hidden Text", f"Recovered:\n\n{text}")

def decode_file():
    file = filedialog.askopenfilename(filetypes=[("Image Files","*.png;*.bmp;*.jpg")])
    if file:
        out = filedialog.asksaveasfilename(title="Save extracted file")
        if out:
            binary = extract_data_bpcs(file)
            bin_to_file(binary, out)
            messagebox.showinfo("Success", f"Recovered file saved as {out}")

def decode_image():
    file = filedialog.askopenfilename(filetypes=[("Image Files","*.png;*.bmp;*.jpg")])
    if file:
        out = filedialog.asksaveasfilename(title="Save extracted image", defaultextension=".png")
        if out:
            binary = extract_data_bpcs(file)
            bin_to_file(binary, out)
            messagebox.showinfo("Success", f"Recovered image saved as {out}")

# --- GUI ---
cover_path = ""
root = Tk(); root.title(" Stego Tool"); root.geometry("550x550")

Button(root, text="Select Cover Image", command=select_image).pack(pady=5)
lbl = Label(root, text="No image selected"); lbl.pack()

Label(root, text="Secret text:").pack()
txt = Text(root, height=8, width=55); txt.pack(pady=5)

Button(root, text="Hide Text ", command=encode_text).pack(pady=10)
Button(root, text="Hide File ", command=encode_file).pack(pady=10)
Button(root, text="Hide Image ", command=encode_image).pack(pady=10)
Button(root, text="Extract Text", command=decode_text).pack(pady=10)
Button(root, text="Extract File", command=decode_file).pack(pady=10)
Button(root, text="Extract Image", command=decode_image).pack(pady=10)

root.mainloop()
