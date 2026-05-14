import cv2
import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os

# ─────────────────────────────────────────────
#  Tema global do CustomTkinter
# ─────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ─────────────────────────────────────────────
#  Paleta de cores
# ─────────────────────────────────────────────
BG_DARK      = "#0d0f14"
BG_PANEL     = "#13161e"
BG_CARD      = "#1a1d27"
ACCENT       = "#00e5ff"
ACCENT2      = "#7b5ea7"
TEXT_PRIMARY = "#e8eaf0"
TEXT_MUTED   = "#5a5f7a"
BORDER       = "#252836"

PREVIEW_W = 400
PREVIEW_H = 300


# ─────────────────────────────────────────────
#  funções auxliares de imagem
# ─────────────────────────────────────────────
def cv2_to_ctk(cv2_img, max_w=PREVIEW_W, max_h=PREVIEW_H) -> ctk.CTkImage:
    """Converte array RGB do OpenCV para CTkImage (redimensionado, sem blur)."""
    h, w = cv2_img.shape[:2]
    scale = min(max_w / w, max_h / h, 1.0)
    new_w, new_h = int(w * scale), int(h * scale)
    resized = cv2.resize(cv2_img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(rgb)
    return ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(new_w, new_h))

def cv2_hsv_raw_to_ctk(hsv_img, max_w=PREVIEW_W, max_h=PREVIEW_H) -> ctk.CTkImage:
    """Exibe array HSV sem nenhuma conversão — bytes brutos como RGB."""
    h, w = hsv_img.shape[:2]
    scale = min(max_w / w, max_h / h, 1.0)
    new_w, new_h = int(w * scale), int(h * scale)
    resized = cv2.resize(hsv_img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    pil_img = Image.fromarray(resized)
    return ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(new_w, new_h))


# ─────────────────────────────────────────────
#  Card de preview (reutilizavel)
# ─────────────────────────────────────────────
class ImageCard(ctk.CTkFrame):
    def __init__(self, parent, title: str, **kwargs):
        super().__init__(parent, fg_color=BG_CARD, corner_radius=12,
                         border_width=1, border_color=BORDER, **kwargs)

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=14, pady=(10, 4))

        ctk.CTkLabel(
            hdr, text=title,
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            text_color=ACCENT
        ).pack(side="left")

        self.dim_lbl = ctk.CTkLabel(
            hdr, text="",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=TEXT_MUTED
        )
        self.dim_lbl.pack(side="right")

        ctk.CTkFrame(self, height=1, fg_color=BORDER).pack(fill="x", padx=8)

        self.img_lbl = ctk.CTkLabel(
            self, text="Sem imagem",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=TEXT_MUTED,
            fg_color="#0a0c10",
            corner_radius=8,
            width=PREVIEW_W,
            height=PREVIEW_H,
        )
        self.img_lbl.pack(padx=12, pady=12)

    def set_image(self, ctk_img: ctk.CTkImage, shape: tuple):
        self.img_lbl.configure(image=ctk_img, text="")
        self.img_lbl.image = ctk_img
        h, w = shape[:2]
        self.dim_lbl.configure(text=f"{w} x {h} px")

    def clear(self):
        self.img_lbl.configure(image=None, text="Sem imagem")
        self.img_lbl.image = None
        self.dim_lbl.configure(text="")


# ─────────────────────────────────────────────
#  main 
# ─────────────────────────────────────────────
class RGBtoHSVApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("RGB2HSV Converter 1.0.1  |  Projeto CG UFAL 2026.1")
        self.configure(fg_color=BG_DARK)
        self.resizable(True, True)
        self.minsize(920, 640)

        self.bgr_img   = None
        self.hsv_img   = None
        self.file_path = ""

        self._build_ui()
        self._center(980, 700)

    def _center(self, w, h):
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _build_ui(self):
        # cabecalho
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=32, pady=(20, 0))

        ctk.CTkLabel(
            hdr, text="Conversor RGB Para HSV ",
            font=ctk.CTkFont("Segoe UI", 24, "bold"),
            text_color=ACCENT
        ).pack(side="left")

        ctk.CTkLabel(
            hdr, text="  com OpenCV",
            font=ctk.CTkFont("Segoe UI", 11),
            text_color=TEXT_MUTED
        ).pack(side="left", pady=(6, 0))

        ctk.CTkFrame(self, height=1, fg_color=BORDER).pack(fill="x", padx=32, pady=(12, 0))

        # barra de controles
        ctrl = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=10)
        ctrl.pack(fill="x", padx=32, pady=14)

        btn_cfg = dict(
            font=ctk.CTkFont("Segoe UI", 11, "bold"),
            corner_radius=8,
            height=36,
        )

        ctk.CTkButton(
            ctrl, text="Abrir Imagem RGB",
            fg_color=ACCENT, text_color="#0a0c10",
            hover_color="#00b8cc",
            command=self._open_image, **btn_cfg
        ).pack(side="left", padx=(14, 8), pady=10)

        self.btn_convert = ctk.CTkButton(
            ctrl, text="Converter para HSV",
            fg_color=ACCENT2, text_color=TEXT_PRIMARY,
            hover_color="#9b7ec7",
            state="disabled",
            command=self._convert, **btn_cfg
        )
        self.btn_convert.pack(side="left", padx=8, pady=10)

        self.btn_save = ctk.CTkButton(
            ctrl, text="Salvar HSV",
            fg_color="#1e3a2f", text_color="#4ade80",
            hover_color="#2d5a42",
            state="disabled",
            command=self._save, **btn_cfg
        )
        self.btn_save.pack(side="left", padx=8, pady=10)

        ctk.CTkButton(
            ctrl, text="Limpar",
            fg_color="transparent", text_color=TEXT_MUTED,
            hover_color=BORDER,
            border_width=1, border_color=BORDER,
            command=self._clear, **btn_cfg
        ).pack(side="left", padx=8, pady=10)

        self.lbl_file = ctk.CTkLabel(
            ctrl, text="Nenhuma imagem carregada",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=TEXT_MUTED
        )
        self.lbl_file.pack(side="right", padx=16)

        # area de previews
        preview_area = ctk.CTkFrame(self, fg_color="transparent")
        preview_area.pack(fill="both", expand=True, padx=32, pady=(0, 14))

        self.card_orig = ImageCard(preview_area, "ORIGINAL  (RGB)")
        self.card_orig.pack(side="left", fill="both", expand=True, padx=(0, 8))

        arrow_frame = ctk.CTkFrame(preview_area, fg_color="transparent", width=48)
        arrow_frame.pack(side="left", fill="y")
        arrow_frame.pack_propagate(False)
        ctk.CTkLabel(
            arrow_frame, text="->",
            font=ctk.CTkFont("Segoe UI", 28, "bold"),
            text_color=ACCENT2
        ).place(relx=0.5, rely=0.5, anchor="center")

        self.card_hsv = ImageCard(preview_area, "CONVERTIDA  (HSV)")
        self.card_hsv.pack(side="left", fill="both", expand=True, padx=(8, 0))

        # barra de status
        status = ctk.CTkFrame(self, fg_color=BG_PANEL, corner_radius=0, height=36)
        status.pack(fill="x", side="bottom")
        status.pack_propagate(False)

        self.lbl_status = ctk.CTkLabel(
            status, text="  Pronto. Abra uma imagem para comecar.",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=TEXT_MUTED, anchor="w"
        )
        self.lbl_status.pack(side="left", padx=20)

        self.lbl_info = ctk.CTkLabel(
            status, text="",
            font=ctk.CTkFont("Segoe UI", 10),
            text_color=ACCENT, anchor="e"
        )
        self.lbl_info.pack(side="right", padx=20)

    def _open_image(self):
        path = filedialog.askopenfilename(
            title="Selecionar imagem",
            filetypes=[
                ("Imagens", "*.jpg *.jpeg *.png *.bmp *.tiff *.tif *.webp"),
                ("Todos os arquivos", "*.*"),
            ]
        )
        if not path:
            return
        # lembrar que esse comando carrega a imagem em formato RGB e converte para BGR que é o padrão do OpenCV
        img = cv2.imread(path)
        if img is None:
            messagebox.showerror("Erro", f"Nao foi possivel abrir:\n{path}")
            return

        self.bgr_img   = img
        self.hsv_img   = None
        self.file_path = path

        ctk_img = cv2_to_ctk(img)
        self.card_orig.set_image(ctk_img, img.shape)
        self.card_hsv.clear()

        self.btn_convert.configure(state="normal")
        self.btn_save.configure(state="disabled")
        self.lbl_file.configure(text=f"{os.path.basename(path)}", text_color=TEXT_PRIMARY)
        self._status(f"Imagem carregada: {img.shape[1]}x{img.shape[0]} px  |  {img.shape[2]} canais")

    def _convert(self):
        if self.bgr_img is None:
            return
        # o comando converte a imagem de RGB para HSV (na verdade o opencv carrega como BGR).
        # Como Exemplo pegamos o valor da cor RGB: (255, 220, 120) e definimos o max e min 
        # max = 255 e min = 120
        # o V será o maior valor = 255/255, entre 0 e 1 (na teoria, no opencv ele multiplica por 255)
        # o S será a diferença entre o max e o min dividido por max2
        # 55-120/255 = 0.5 (mesma coisa do V, no openCV multiplica por 255).
        # o H será o valor do angulo da cor
        # o offset 0,2,4 é pra determinar a região do angulo, vermelho 0, verde 120, Azul 240
        #se o resultado de H for negativo soma + 360
        # para calcular o H, usamos a formula: 
        # H = 60 × { 0 + (G - B) / (max - min),   se max = R
        #  { 2 + (B - R) / (max - min),   se max = G
        #  { 4 + (R - G) / (max - min),   se max = B
        # sabendo o vermelho é o max, fica: 
        # H = 60 × { 0 + (220 - 120) / (255 - 120) }
        # H = 60 × { 0 + 100 / 135}
        # H = 60 ×  0.7407...
        # H = 44.442...
        # H = 44.442°, S = 0.5, V = 1
        # no opencv a diferença é que o resultado de H é divido por 2, pois o range é 0-179 
        # essas mundaças são para utilizar o uint8 (0 a 255).
        #no openCV fica H= 22.22°, S= 127.5, V= 255.


        self.hsv_img = cv2.cvtColor(self.bgr_img, cv2.COLOR_BGR2HSV)
        ctk_img      = cv2_hsv_raw_to_ctk(self.hsv_img)

        self.card_hsv.set_image(ctk_img, self.hsv_img.shape)
        self.btn_save.configure(state="normal")
        self._status("Conversao RGB -> HSV concluida com sucesso.")

    def _save(self):
        if self.hsv_img is None:
            return

        base, ext = os.path.splitext(os.path.basename(self.file_path))
        save_path = filedialog.asksaveasfilename(
            title="Salvar imagem HSV",
            defaultextension=ext or ".png",
            initialfile=f"{base}_hsv{ext or '.png'}",
            filetypes=[
                ("PNG",  "*.png"),
                ("JPEG", "*.jpg"),
                ("BMP",  "*.bmp"),
                ("Todos os arquivos", "*.*"),
            ]
        )
        if not save_path:
            return

        img_pil2 = Image.fromarray(self.hsv_img)
        img_pil2.save(save_path)
        self._status(f"Imagem HSV salva em: {save_path}")
        messagebox.showinfo("Salvo!", f"Imagem HSV salva com sucesso em:\n{save_path}")

    def _clear(self):
        self.bgr_img   = None
        self.hsv_img   = None
        self.file_path = ""

        self.card_orig.clear()
        self.card_hsv.clear()

        self.btn_convert.configure(state="disabled")
        self.btn_save.configure(state="disabled")
        self.lbl_file.configure(text="Nenhuma imagem carregada", text_color=TEXT_MUTED)
        self._status("Pronto. Abra uma imagem para comecar.")
        self.lbl_info.configure(text="")

    def _status(self, msg: str):
        self.lbl_status.configure(text=f"  {msg}", text_color=TEXT_PRIMARY)


# ─────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = RGBtoHSVApp()
    app.mainloop()