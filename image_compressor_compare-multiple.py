import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import os
import tempfile

class ImageCompressorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Compressor & Converter")
        self.root.geometry("1000x650")

        self.image_paths = []
        self.current_index = 0
        self.temp_preview = None

        # ===== TOP FRAME =====
        top = tk.Frame(root)
        top.pack(pady=10)

        tk.Button(top, text="Pilih Gambar (Multiple)", command=self.select_images).pack(side="left", padx=5)

        tk.Label(top, text="Kualitas:").pack(side="left")
        self.quality = tk.IntVar(value=80)
        tk.Scale(top, from_=30, to=95, orient="horizontal",
                 variable=self.quality, command=self.update_preview).pack(side="left")

        tk.Label(top, text="Output Format:").pack(side="left", padx=5)
        self.format_var = tk.StringVar(value="JPG")
        tk.OptionMenu(top, self.format_var, "JPG", "PNG", "WEBP", command=lambda _: self.update_preview()).pack(side="left")

        tk.Label(top, text="Nama Folder Output:").pack(side="left", padx=5)
        self.folder_entry = tk.Entry(top, width=18)
        self.folder_entry.insert(0, "hasil_generate")
        self.folder_entry.pack(side="left")

        tk.Button(top, text="Compress Semua", command=self.compress_all).pack(side="left", padx=5)
        tk.Button(top, text="Hapus Image", fg="red", command=self.delete_image).pack(side="left", padx=5)

        # ===== PROGRESS BAR =====
        self.progress = ttk.Progressbar(root, length=600, mode="determinate")
        self.progress.pack(pady=5)

        # ===== NAVIGATION =====
        nav = tk.Frame(root)
        nav.pack()

        tk.Button(nav, text="<< Prev", command=self.prev_image).pack(side="left")
        self.index_label = tk.Label(nav, text="0 / 0")
        self.index_label.pack(side="left", padx=10)
        tk.Button(nav, text="Next >>", command=self.next_image).pack(side="left")

        # ===== PREVIEW =====
        preview = tk.Frame(root)
        preview.pack(expand=True)

        tk.Label(preview, text="Asli").grid(row=0, column=0)
        tk.Label(preview, text="Hasil").grid(row=0, column=1)

        self.left_img = tk.Label(preview)
        self.left_img.grid(row=1, column=0, padx=10)

        self.right_img = tk.Label(preview)
        self.right_img.grid(row=1, column=1, padx=10)

        self.size_info = tk.Label(root, font=("Arial", 10, "bold"))
        self.size_info.pack(pady=10)

    # ================= FUNCTIONS =================

    def select_images(self):
        new_images = filedialog.askopenfilenames(
            filetypes=[("Images", "*.jpg *.jpeg *.png *.webp")]
        )

        if not new_images:
            return

        # Append, bukan replace
        self.image_paths.extend(new_images)

        # Jika upload pertama → tampil langsung
        if len(self.image_paths) == len(new_images):
            self.current_index = 0
            self.update_preview()
        else:
            # Tetap tampilkan current index
            self.update_index_label()

    def update_preview(self, event=None):
        if not self.image_paths:
            return

        path = self.image_paths[self.current_index]

        # Preview original
        img = Image.open(path)
        img_preview = img.copy()
        img_preview.thumbnail((420, 420))
        self.tk_ori = ImageTk.PhotoImage(img_preview)
        self.left_img.config(image=self.tk_ori)

        # Convert mode jika perlu
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")

        # Temp preview compressed
        fd, self.temp_preview = tempfile.mkstemp()
        os.close(fd)

        fmt = self.format_var.get()

        if fmt == "WEBP":
            img.save(self.temp_preview, "WEBP", quality=self.quality.get(), method=6)
        elif fmt == "PNG":
            img.save(self.temp_preview, "PNG", optimize=True)
        else:
            img.save(self.temp_preview, "JPEG", quality=self.quality.get(), optimize=True)

        # Preview compressed
        preview_img = Image.open(self.temp_preview)
        preview_img.thumbnail((420, 420))
        self.tk_comp = ImageTk.PhotoImage(preview_img)
        self.right_img.config(image=self.tk_comp)

        # Size info
        ori = os.path.getsize(path) / 1024
        comp = os.path.getsize(self.temp_preview) / 1024

        self.size_info.config(
            text=f"Asli: {ori:.2f} KB  |  Hasil: {comp:.2f} KB  |  Format: {fmt}"
        )

        self.update_index_label()

    def next_image(self):
        if self.current_index < len(self.image_paths) - 1:
            self.current_index += 1
            self.update_preview()

    def prev_image(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.update_preview()

    def update_index_label(self):
        self.index_label.config(
            text=f"{self.current_index + 1} / {len(self.image_paths)}"
            if self.image_paths else "0 / 0"
        )

    def delete_image(self):
        if not self.image_paths:
            return

        confirm = messagebox.askyesno(
            "Hapus Image",
            "Hapus gambar ini dari daftar?"
        )
        if not confirm:
            return

        del self.image_paths[self.current_index]

        if self.image_paths:
            if self.current_index >= len(self.image_paths):
                self.current_index = len(self.image_paths) - 1
            self.update_preview()
        else:
            self.left_img.config(image="")
            self.right_img.config(image="")
            self.size_info.config(text="Tidak ada gambar")
            self.index_label.config(text="0 / 0")

    def compress_all(self):
        if not self.image_paths:
            messagebox.showerror("Error", "Pilih gambar terlebih dahulu")
            return

        folder = self.folder_entry.get().strip()
        if not folder:
            messagebox.showerror("Error", "Nama folder output kosong")
            return

        base_dir = os.path.dirname(os.path.abspath(__file__))
        out_dir = os.path.join(base_dir, folder)
        os.makedirs(out_dir, exist_ok=True)

        self.progress["maximum"] = len(self.image_paths)
        self.progress["value"] = 0

        for i, path in enumerate(self.image_paths):
            img = Image.open(path)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            name = os.path.splitext(os.path.basename(path))[0]
            fmt = self.format_var.get()

            if fmt == "WEBP":
                save_path = os.path.join(out_dir, name + ".webp")
                img.save(save_path, "WEBP", quality=self.quality.get(), method=6)
            elif fmt == "PNG":
                save_path = os.path.join(out_dir, name + ".png")
                img.save(save_path, "PNG", optimize=True)
            else:
                save_path = os.path.join(out_dir, name + ".jpg")
                img.save(save_path, "JPEG", quality=self.quality.get(), optimize=True)

            self.progress["value"] = i + 1
            self.root.update_idletasks()

        messagebox.showinfo("Sukses", f"Semua gambar berhasil disimpan di:\n{out_dir}")


if __name__ == "__main__":
    root = tk.Tk()
    app = ImageCompressorApp(root)
    root.mainloop()
