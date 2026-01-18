import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
import tempfile

class ImageCompressorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Compressor Preview")
        self.root.geometry("900x550")

        self.image_path = None
        self.temp_compressed = None

        # ===== TOP =====
        top = tk.Frame(root)
        top.pack(pady=10)

        tk.Button(top, text="Pilih Gambar", command=self.select_image).pack(side="left", padx=5)

        tk.Label(top, text="Kualitas:").pack(side="left")
        self.quality = tk.IntVar(value=80)
        tk.Scale(top, from_=30, to=95, orient="horizontal",
                 variable=self.quality, command=self.update_preview).pack(side="left")

        tk.Button(top, text="Simpan Hasil", command=self.save_image).pack(side="left", padx=5)

        # ===== IMAGE PREVIEW =====
        preview = tk.Frame(root)
        preview.pack(expand=True)

        self.left_label = tk.Label(preview, text="Gambar Asli")
        self.left_label.grid(row=0, column=0)

        self.right_label = tk.Label(preview, text="Hasil Kompresi")
        self.right_label.grid(row=0, column=1)

        self.left_img = tk.Label(preview)
        self.left_img.grid(row=1, column=0, padx=10)

        self.right_img = tk.Label(preview)
        self.right_img.grid(row=1, column=1, padx=10)

        # ===== SIZE INFO =====
        self.size_info = tk.Label(root, text="", font=("Arial", 10, "bold"))
        self.size_info.pack(pady=10)

    def select_image(self):
        self.image_path = filedialog.askopenfilename(
            filetypes=[("Image Files", "*.jpg *.jpeg *.png")]
        )
        if self.image_path:
            self.show_original()
            self.update_preview()

    def show_original(self):
        img = Image.open(self.image_path)
        img.thumbnail((400, 400))
        self.tk_original = ImageTk.PhotoImage(img)
        self.left_img.config(image=self.tk_original)

    def update_preview(self, event=None):
        if not self.image_path:
            return

        img = Image.open(self.image_path)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")

        # temp file
        fd, self.temp_compressed = tempfile.mkstemp(suffix=".jpg")
        os.close(fd)

        img.save(self.temp_compressed, "JPEG",
                 quality=self.quality.get(), optimize=True)

        preview_img = Image.open(self.temp_compressed)
        preview_img.thumbnail((400, 400))
        self.tk_compressed = ImageTk.PhotoImage(preview_img)
        self.right_img.config(image=self.tk_compressed)

        original_size = os.path.getsize(self.image_path) / 1024
        compressed_size = os.path.getsize(self.temp_compressed) / 1024

        self.size_info.config(
            text=f"Ukuran Asli: {original_size:.2f} KB    |    "
                 f"Hasil Kompresi: {compressed_size:.2f} KB"
        )

    def save_image(self):
        if not self.temp_compressed:
            return

        save_path = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[("JPEG", "*.jpg")]
        )

        if save_path:
            os.replace(self.temp_compressed, save_path)
            messagebox.showinfo("Sukses", "Gambar berhasil disimpan")

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageCompressorApp(root)
    root.mainloop()
