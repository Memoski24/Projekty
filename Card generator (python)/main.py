import os
import tkinter as tk
from tkinter import simpledialog, messagebox, filedialog, Listbox, Toplevel
from PIL import Image, ImageTk
import json

try:
    from reportlab.pdfgen import canvas as pdfcanvas
    from reportlab.lib.pagesizes import A4
except ImportError:
    pdfcanvas = None

class CardGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Generator Kart do Gry")

        self.root.configure(bg='#f0f0f0')

        # Style
        self.styles = {
            "label": {
                "fg": "#2c3e50",
                "font": ("Segoe UI", 12, "bold"),
                "padx": 8,
                "pady": 5
            },
            "entry": {
                "bg": "#ffffff",
                "fg": "#34495e",
                "font": ("Segoe UI", 11),
                "borderwidth": 1,
                "relief": "flat",
                "highlightbackground": "#dfe6e9",
                "highlightthickness": 1,
                "highlightcolor": "#74b9ff",
                "insertbackground": "#3498db",
            },
            "stat_label": {
                "bg": "#e8f8eb",
                "fg": "#29b973",
                "font": ("Segoe UI", 10, "bold"),
                "padx": 8,
                "pady": 4,
                "relief": "ridge",
                "borderwidth": 1
            },
            "button": {
                "bg": "#3dd03f",
                "fg": "white",
                "font": ("Segoe UI", 10, "bold"),
                "activebackground": "#586ff0",
                "activeforeground": "white",
                "borderwidth": 0,
                "relief": "flat",
                "padx": 12,
                "pady": 6,
                "cursor": "hand2",
                "highlightthickness": 0,  # usuwa domyślny border
                "bd": 0
            },
            "button_hover": {
                "bg": "#76e75d",
                "fg": "white"
            },
            "menubar": {
                "bg": "#a6f4a6",
                "fg": "#2c3e50",
                "activebackground": "#3498db",
                "activeforeground": "white",
                "relief": "flat",
                "font": ("Segoe UI", 10)
            },
            "menu": {
                "bg": "#cef9ce",
                "fg": "#2c3e50",
                "activebackground": "#3498db",
                "activeforeground": "white",
                "relief": "flat",
                "borderwidth": 0
            },
            "radio": {
                "bg": "#f0f0f0",
                "fg": "#2c3e50",
                "selectcolor": "#34db7f",
                "font": ("Segoe UI", 10),
                "padx": 10,
                "pady": 3,
                "borderwidth": 0
            }
        }

        self.project = {"name": "", "cards": []}
        self.project_path = None
        self.library_dir = "library"
        os.makedirs(self.library_dir, exist_ok=True)

        self.card_width, self.card_height = self.ask_card_size()

        self.magic_bg_image = None
        self.magic_back_image = None
        self.pokemon_bg_image = None
        self.pokemon_back_image = None
        self.yugioh_bg_image = None
        self.yugioh_back_image = None

        
        self.main_frame = tk.Frame(root)
        self.main_frame.pack(pady=20)

        self.canvas = tk.Canvas(self.main_frame, width=self.card_width, height=self.card_height, bg="white")
        self.canvas.pack(side="left")
        tk.Label(self.main_frame, text="   ").pack(side="left")
        self.back_canvas = tk.Canvas(self.main_frame, width=self.card_width, height=self.card_height, bg="white")
        self.back_canvas.pack(side="left")


        menubar = tk.Menu(self.root, **self.styles["menubar"])
        self.root.config(menu=menubar)
        karta_menu = tk.Menu(menubar, tearoff=0, **self.styles["menu"])
        menubar.add_cascade(label="Opcje", menu=karta_menu)
        karta_menu.add_command(label="Zmień rozmiar karty", command=self.change_card_size)
        karta_menu.add_command(label="Dodaj obraz...", command=self.add_user_image)
        karta_menu.add_separator()
        karta_menu.add_command(label="Zapisz kartę do projektu", command=self.save_card_to_project)
        karta_menu.add_command(label="Eksportuj projekt do PDF", command=self.export_project_to_pdf)

        font_menu = tk.Menu(menubar, tearoff=0, **self.styles["menu"])
        menubar.add_cascade(label="Czcionki", menu=font_menu)
        title_menu = tk.Menu(font_menu, tearoff=0, **self.styles["menu"])
        font_menu.add_cascade(label="Tytuł", menu=title_menu)
        title_menu.add_command(label="Zmień styl i rozmiar...", command=lambda: self.change_font("title"))
        subtitle_menu = tk.Menu(font_menu, tearoff=0, **self.styles["menu"])
        font_menu.add_cascade(label="Podtytuł", menu=subtitle_menu)
        subtitle_menu.add_command(label="Zmień styl i rozmiar...", command=lambda: self.change_font("subtitle"))
        desc_menu = tk.Menu(font_menu, tearoff=0, **self.styles["menu"])
        font_menu.add_cascade(label="Opis", menu=desc_menu)
        desc_menu.add_command(label="Zmień styl i rozmiar...", command=lambda: self.change_font("desc"))
        atk_menu = tk.Menu(font_menu, tearoff=0, **self.styles["menu"])
        font_menu.add_cascade(label="Atak", menu=atk_menu)
        atk_menu.add_command(label="Zmień styl i rozmiar...", command=lambda: self.change_font("atk"))
        def_menu = tk.Menu(font_menu, tearoff=0, **self.styles["menu"])
        font_menu.add_cascade(label="Obrona", menu=def_menu)
        def_menu.add_command(label="Zmień styl i rozmiar...", command=lambda: self.change_font("def"))

        self.card_name_var = tk.StringVar()
        self.card_subtitle_var = tk.StringVar()
        self.card_desc_var = tk.StringVar()
        self.card_atk_var = tk.StringVar()
        self.card_def_var = tk.StringVar()

        self.card_name_var.trace_add("write", self.update_preview)
        self.card_subtitle_var.trace_add("write", self.update_preview)
        self.card_desc_var.trace_add("write", self.update_preview)
        self.card_atk_var.trace_add("write", self.update_preview)
        self.card_def_var.trace_add("write", self.update_preview)

        self.label_name = tk.Label(root, text="Nazwa karty:", **self.styles["label"])
        self.label_name.pack()
        self.entry_name = tk.Entry(root, textvariable=self.card_name_var, **self.styles["entry"])
        self.entry_name.pack()
        self.entry_name.insert(0, "Wpisz nazwę karty...")

        self.label_subtitle = tk.Label(root, text="Tytuł opisu:", **self.styles["label"])
        self.label_subtitle.pack()
        self.entry_subtitle = tk.Entry(root, textvariable=self.card_subtitle_var, **self.styles["entry"])
        self.entry_subtitle.pack()
        self.entry_subtitle.insert(0, "Wpisz tytuł opisu...")

        self.label_desc = tk.Label(root, text="Opis karty:", **self.styles["label"])
        self.label_desc.pack()
        self.entry_desc = tk.Entry(root, textvariable=self.card_desc_var, **self.styles["entry"])
        self.entry_desc.pack()
        self.entry_desc.insert(0, "Wpisz opis karty...")

        self.label_atk = tk.Label(root, text="Atak karty:", **self.styles["stat_label"])
        self.label_atk.pack()
        self.entry_atk = tk.Entry(root, textvariable=self.card_atk_var, **self.styles["entry"])
        self.entry_atk.pack()
        self.entry_atk.insert(0, "atak")

        self.label_def = tk.Label(root, text="Obrona karty:", **self.styles["stat_label"])
        self.label_def.pack()
        self.entry_def = tk.Entry(root, textvariable=self.card_def_var, **self.styles["entry"])
        self.entry_def.pack()
        self.entry_def.insert(0, "obrona")

        self.atkdef_pos = [self.card_width // 2, self.card_height - 18]
        self.atkdef_dragging = False

        reset_btn = tk.Button(root, text="Resetuj pozycje tekstów", command=self.reset_text_positions, **self.styles["button"])
        reset_btn.pack(pady=5)

        self._drag_data = {"x": 0, "y": 0, "moving": False, "which": None}
        self.card_name_pos = list(getattr(self, "card_template", {}).get("name_pos", (self.card_width // 2, 50)))
        self.card_subtitle_pos = list(getattr(self, "card_template", {}).get("subtitle_pos", (self.card_width // 2, 70)))
        self.card_desc_pos = [
            self.card_template.get("desc_x", int(self.card_width * 0.10)),
            self.card_template.get("desc_y", getattr(self, "card_template", {}).get("desc_pos", (self.card_width // 2, self.card_height - 40))[1])
        ]
        self.card_atk_pos = list(getattr(self, "card_template", {}).get("atk_pos", (self.card_width // 2, 20)))
        self.card_def_pos = list(getattr(self, "card_template", {}).get("def_pos", (self.card_width // 2, 10)))

        self.canvas.bind("<ButtonPress-1>", self.handle_start_move)
        self.canvas.bind("<B1-Motion>", self.handle_move)
        self.canvas.bind("<ButtonRelease-1>", self.handle_end_move)
        self.canvas.bind("<Double-Button-1>", self.edit_text_box)
        self.canvas.bind("<Motion>", self.check_resize_hover)
        self.canvas.bind("<ButtonPress-1>", self.start_image_action, add="+")
        self.canvas.bind("<B1-Motion>", self.move_or_resize_image, add="+")
        self.canvas.bind("<ButtonRelease-1>", self.end_image_action, add="+")

        self.root.after(100, self.check_hide_subtitle_field)

        self.user_image = None
        self.user_image_size = [100, 100]
        self.user_image_pos = [self.card_width // 2, self.card_height // 2]
        self._show_resize_indicator = False

        self.update_preview()
        self.update_text_fields_visibility()

        self.cards = []
        self.selected_card_index = None

        self.card_listbox = Listbox(root, width=30)
        self.card_listbox.pack(side="left", fill="y")
        self.card_listbox.bind("<<ListboxSelect>>", self.on_card_select)

        btn_frame = tk.Frame(root)
        btn_frame.pack(side="left", fill="y")
        self.btn_add_card = tk.Button(btn_frame, text="Add Card", command=self.add_card, **self.styles["button"])
        self.btn_add_card.pack(fill="x", pady=(5, 5))
        self.btn_edit_card = tk.Button(btn_frame, text="Edit Card", command=self.edit_card, **self.styles["button"])
        self.btn_edit_card.pack(fill="x", pady=(0, 5))
        self.btn_delete_card = tk.Button(btn_frame, text="Delete Card", command=self.delete_card, **self.styles["button"])
        self.btn_delete_card.pack(fill="x", pady=(0, 5))
        self.btn_extract_project = tk.Button(btn_frame, text="Extract Project", command=self.extract_project, **self.styles["button"])
        self.btn_extract_project.pack(fill="x", pady=(0, 5))

        self.update_text_fields_visibility()
        self.apply_template_background()
        self.load_card_back()
        self.update_preview()
        self.open_project_on_startup()

        buttons = [reset_btn, self.btn_add_card, self.btn_edit_card, self.btn_delete_card, self.btn_extract_project]

        for btn in buttons:
            def on_enter(e, widget):
                widget.config(**self.styles["button_hover"])

            def on_leave(e, widget):
                widget.config(**self.styles["button"])
            btn.bind("<Enter>", lambda e, b=btn: on_enter(e, b))
            btn.bind("<Leave>", lambda e, b=btn: on_leave(e, b))

    def load_magic_bg(self):
        try:
            img = Image.open("template_magic.jpg")  # Upewnij się, że ten plik jest w folderze projektu
            img = img.resize((self.card_width, self.card_height), Image.LANCZOS)
            self.magic_bg_image = ImageTk.PhotoImage(img)
        except Exception as e:
            print(f"Nie można załadować tła Magic: {e}")
            self.magic_bg_image = None

    def load_pokemon_bg(self):
        # Load and resize the image to fit the card size
        try:
            img = Image.open("template_pokemon.jpg") 
            img = img.resize((self.card_width, self.card_height), Image.LANCZOS)
            self.pokemon_bg_image = ImageTk.PhotoImage(img)
        except Exception as e:
            print("Nie można załadować tła Pokemon:", e)
            self.pokemon_bg_image = None

    def load_yugioh_bg(self):
        # Load and resize the image to fit the card size
        try:
            img = Image.open("template_yugioh.jpg") 
            img = img.resize((self.card_width, self.card_height), Image.LANCZOS)
            self.yugioh_bg_image = ImageTk.PhotoImage(img)
        except Exception as e:
            print("Nie można załadować tła Yu-Gi-Oh:", e)
            self.yugioh_bg_image = None

    #awersy kart 
    def load_magic_back(self):
        # Load and resize the back image to fit the card size
        try:
            img = Image.open("template_magic_back.jpg")  # Upewnij się, że ten plik jest w folderze projektu
            img = img.resize((self.card_width, self.card_height), Image.LANCZOS)
            self.magic_back_image = ImageTk.PhotoImage(img)
        except Exception as e:
            print(f"Nie można załadować tyłu Magic: {e}")
            self.magic_back_image = None

    def load_pokemon_back(self):
        # Load and resize the back image to fit the card size
        try:
            img = Image.open("template_pokemon_back.jpg") 
            img = img.resize((self.card_width, self.card_height), Image.LANCZOS)
            self.pokemon_back_image = ImageTk.PhotoImage(img)
        except Exception as e:
            print("Nie można załadować tyłu Pokemon:", e)
            self.pokemon_back_image = None

    def load_yugioh_back(self):
        # Load and resize the back image to fit the card size
        try:
            img = Image.open("template_yugioh_back.jpg") 
            img = img.resize((self.card_width, self.card_height), Image.LANCZOS)
            self.yugioh_back_image = ImageTk.PhotoImage(img)
        except Exception as e:
            print("Nie można załadować tyłu Yu-Gi-Oh:", e)
            self.yugioh_back_image = None


    #jakie są nazwy
    #name to name
    #width i height są w px, trzeba konwertować z mm
    #font - defaultowy font style, size i bold czy nie dla tytułu
    #name_pos - pozycja tytułu na karcie
    #subtitle_font - font dla podtytułu
    #subtitle_pos - pozycja podtytułu na karcie
    #desc_font - font dla opisu
    #desc_pos - pozycja opisu na karcie
    #desc_x, desc_y - pozycja opisu w px od lewej i góry
    #desc_width - szerokość opisu w px
    #bg - kolor tła karty

    def load_card_back(self):
        template_name = getattr(self, "card_template", {}).get("name", "")
        if template_name.startswith("Magic"):
            self.load_magic_back()
        elif template_name.startswith("Pokémon"):
            self.load_pokemon_back()
        elif template_name.startswith("Yu-Gi-Oh"):
            self.load_yugioh_back()

    def apply_template_background(self):
        template_name = getattr(self, "card_template", {}).get("name", "")
        if template_name.startswith("Magic"):
            self.load_magic_bg()
        elif template_name.startswith("Pokémon"):
            self.load_pokemon_bg()
        elif template_name.startswith("Yu-Gi-Oh"):
            self.load_yugioh_bg()

    def ask_card_size(self):
        templates = [
            {
                "name": "Magic: The Gathering (63x88 mm)",
                "width": 252, "height": 352,
                "font": ("Garamond", 16, "bold"),
                "name_pos": (126, 30),
                "subtitle_font": ("Garamond", 12, "italic"),
                "subtitle_pos": (66, 205),
                "desc_font": ("Garamond", 14),
                "desc_pos": (66, 230),
                "desc_x": int(252 * 0.10),
                "desc_y": 230,
                "desc_width": int(252 * 0.80),
                "bg": "#e6d8b8"
            },
            {
                "name": "Pokémon (63x88 mm)",
                "width": 252, "height": 352,
                "font": ("Arial Black", 10, "bold"),
                "name_pos": (110, 20),
                "subtitle_font": ("Garamond", 12, "italic"),
                "subtitle_pos": (170, 310),
                "desc_font": ("Arial", 13),
                "desc_pos": (66, 205),
                "bg": "#f8f8f8"
            },
            {
                "name": "Yu-Gi-Oh! (59x86 mm)",
                "width": 236, "height": 344,
                "font": ("Times New Roman", 18, "bold"),
                "name_pos": (118, 28),
                "desc_font": ("Times New Roman", 12),
                "desc_pos": (30, 205),
                "atk_pos": (200, 250),
                "def_pos": (200, 240),
                "bg": "#e3cfa7"
            },
            {
                "name": "Własny rozmiar...",
                "width": "custom", "height": "custom",
                "font": ("Arial", 18, "bold"),
                "name_pos": (100, 50),
                "desc_font": ("Arial", 12),
                "desc_pos": (100, 200),
                "bg": "#ffffff"
            }
        ]

        size_window = tk.Toplevel(self.root)
        size_window.title("Wybierz szablon karty")
        size_window.grab_set()
        size_window.transient(self.root)

        tk.Label(size_window, text="Wybierz szablon karty:", **self.styles["label"]).pack(pady=10)
        selected = tk.StringVar(value="0")

        radio_frame = tk.Frame(size_window, bg=self.styles['radio']['bg'])
        radio_frame.pack(padx=10, pady=5)

        for idx, tpl in enumerate(templates):
            rb = tk.Radiobutton(
                radio_frame,
                text=tpl["name"],
                variable=selected,
                value=str(idx),
                **{k: v for k, v in self.styles["radio"].items() 
                if k in ('bg', 'fg', 'font', 'padx', 'pady', 'selectcolor', 'activebackground')}
            )
            rb.pack(anchor="w", fill="x")
            result = {}

        def confirm():
            idx = int(selected.get())
            tpl = templates[idx]
            if tpl["width"] != "custom":
                self.card_template = tpl
                result["width"] = tpl["width"]
                result["height"] = tpl["height"]
                size_window.destroy()
            else:
                width = simpledialog.askinteger("Szerokość", "Podaj szerokość karty (px):", minvalue=50, maxvalue=1000, parent=size_window)
                height = simpledialog.askinteger("Wysokość", "Podaj wysokość karty (px):", minvalue=50, maxvalue=1500, parent=size_window)
                if not width or not height:
                    messagebox.showinfo("Info", "Wybrano domyślny szablon Magic.")
                    self.card_template = templates[0]
                    result["width"] = templates[0]["width"]
                    result["height"] = templates[0]["height"]
                else:
                    custom_tpl = dict(tpl)
                    custom_tpl["width"] = width
                    custom_tpl["height"] = height
                    custom_tpl["name_pos"] = (width // 2, 50)
                    self.card_template = custom_tpl
                    result["width"] = width
                    result["height"] = height
                size_window.destroy()

        tk.Button(size_window, text="OK", command=confirm, **self.styles["button"]).pack(pady=10)
        size_window.wait_window()
        return result.get("width", 252), result.get("height", 352)

    def change_card_size(self):
        """Zmienia rozmiar karty i aktualizuje podgląd."""
        self.card_width, self.card_height = self.ask_card_size()
        self.canvas.config(width=self.card_width, height=self.card_height)
        self.back_canvas.config(width=self.card_width, height=self.card_height)
        self.update_preview()

    def change_font(self, field):
        """Zmienia czcionkę i rozmiar dla wybranego pola."""
        import tkinter.font as tkfont
        from tkinter import simpledialog

        # Pobierz aktualne ustawienia
        if field == "title":
            current = self.card_template.get("font", ("Arial", 18, "bold"))
        elif field == "subtitle":
            current = self.card_template.get("subtitle_font", ("Arial", 12, "italic"))
        elif field == "desc":
            current = self.card_template.get("desc_font", ("Arial", 12))
        else:
            return

        # Dialog wyboru czcionki i rozmiaru
        font_families = sorted(list(tkfont.families()))
        font_win = tk.Toplevel(self.root)
        font_win.title("Wybierz czcionkę")
        font_win.grab_set()
        tk.Label(font_win, text="Czcionka:").grid(row=0, column=0, padx=5, pady=5)
        font_var = tk.StringVar(value=current[0])
        font_box = tk.OptionMenu(font_win, font_var, *font_families)
        font_box.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(font_win, text="Rozmiar:").grid(row=1, column=0, padx=5, pady=5)
        size_var = tk.IntVar(value=current[1])
        size_entry = tk.Entry(font_win, textvariable=size_var, width=5)
        size_entry.grid(row=1, column=1, padx=5, pady=5)

        style_var = tk.StringVar(value=current[2] if len(current) > 2 else "")
        tk.Label(font_win, text="Styl (np. bold, italic):").grid(row=2, column=0, padx=5, pady=5)
        style_entry = tk.Entry(font_win, textvariable=style_var, width=10)
        style_entry.grid(row=2, column=1, padx=5, pady=5)

        def apply_font():
            font_tuple = (font_var.get(), size_var.get())
            style = style_var.get().strip()
            if style:
                font_tuple += (style,)
            if field == "title":
                self.card_template["font"] = font_tuple
            elif field == "subtitle":
                self.card_template["subtitle_font"] = font_tuple
            elif field == "desc":
                self.card_template["desc_font"] = font_tuple
            font_win.destroy()
            self.update_preview()

        tk.Button(font_win, text="OK", command=apply_font).grid(row=3, column=0, columnspan=2, pady=10)

    def check_hide_subtitle_field(self):
        template_name = getattr(self, "card_template", {}).get("name", "")
        if template_name.startswith("Yu-Gi-Oh!"):
            self.label_subtitle.pack_forget()
            self.entry_subtitle.pack_forget()
        else:
            self.label_subtitle.pack()
            self.entry_subtitle.pack()

    def update_text_fields_visibility(self):
        """Show or hide ATK/DEF fields depending on the template."""
        template_name = getattr(self, "card_template", {}).get("name", "")
        # Yu-Gi-Oh! has ATK/DEF
        if template_name.startswith("Yu-Gi-Oh!"):
            self.label_atk.pack()
            self.entry_atk.pack()
            self.label_def.pack()
            self.entry_def.pack()
        else:
            self.label_atk.pack_forget()
            self.entry_atk.pack_forget()
            self.label_def.pack_forget()
            self.entry_def.pack_forget()

    def update_preview(self, *args):
        """Automatycznie aktualizuje podgląd karty przy każdej zmianie."""

        if not hasattr(self, "card_template"):
            return
        if not hasattr(self, "canvas"):
            return
        if not hasattr(self, "entry_name") or not hasattr(self, "entry_subtitle") or not hasattr(self, "entry_desc"):
            return
        if not hasattr(self, "user_image"):
            self.user_image = None

        self.canvas.delete("all")
        self.back_canvas.delete("all")

        card_name = self.card_name_var.get()
        card_subtitle = self.card_subtitle_var.get()
        card_desc = self.card_desc_var.get()
        template_name = self.card_template.get("name", "")

        # Draw background color first
        bg = getattr(self, "card_template", {}).get("bg", "#ffffff")
        self.canvas.create_rectangle(0, 0, self.card_width, self.card_height, fill=bg, outline=bg)

        # Draw Magic background image above color if selected
        if template_name.startswith("Magic") and self.magic_bg_image:
            self.canvas.create_image(0, 0, anchor="nw", image=self.magic_bg_image)
        elif template_name.startswith("Pokémon") and self.pokemon_bg_image:
            self.canvas.create_image(0, 0, anchor="nw", image=self.pokemon_bg_image)
        elif template_name.startswith("Yu-Gi-Oh!") and self.yugioh_bg_image:
            self.canvas.create_image(0, 0, anchor="nw", image=self.yugioh_bg_image)

        # Przywróć domyślne fonty i kolory dla pól
        for entry in [self.entry_name, self.entry_subtitle, self.entry_desc]:
            entry.config(**self.styles["entry"])
        for label in [self.label_name, self.label_subtitle, self.label_desc]:
            label.config(**self.styles["label"])

        # Rysowanie prostokąta karty
        self.canvas.create_rectangle(10, 10, self.card_width-10, self.card_height-10, outline="black", width=2)

        # --- Moveable ATK/DEF for Yu-Gi-Oh! at the bottom right, only numbers, both moveable ---
        if template_name.startswith("Yu-Gi-Oh!"):
            atk = self.card_atk_var.get()
            if not atk or atk == "atak":
                atk = ""
            deff = self.card_def_var.get()
            if not deff or deff == "obrona":
                deff = ""

            font_atkdef = ("Times New Roman", 9, "bold")
            # Default positions if not set or after reset (Yu-Gi-Oh! only)
            if not hasattr(self, "atk_pos") or not isinstance(self.atk_pos, list):
                self.atk_pos = [self.card_width - 85, self.card_height - 18]  # slightly more right and down
            if not hasattr(self, "def_pos") or not isinstance(self.def_pos, list):
                self.def_pos = [self.card_width - 35, self.card_height - 18]  # slightly more right and down

            # Draw ATK (moveable)
            self.atk_text_id = self.canvas.create_text(
                self.atk_pos[0], self.atk_pos[1],
                text=atk, font=font_atkdef, fill="black", anchor="se", tags="atk"
            )
            # Draw DEF (moveable)
            self.def_text_id = self.canvas.create_text(
                self.def_pos[0], self.def_pos[1],
                text=deff, font=font_atkdef, fill="black", anchor="se", tags="def"
            )

            # --- Hide description title for Yu-Gi-Oh! ---
            self.card_subtitle_text_id = None

            # --- Card name (ensure visible and moveable) ---
            font = getattr(self, "card_template", {}).get("font", ("Arial", 18, "bold"))
            name_pos = getattr(self, "card_template", {}).get("name_pos", (self.card_width // 2, 50))
            if not hasattr(self, "card_name_pos") or not isinstance(self.card_name_pos, list):
                self.card_name_pos = list(name_pos)
            pos = self.card_name_pos
            self.card_name_text_id = self.canvas.create_text(
                pos[0], pos[1],
                text=card_name, font=font, tags="cardname"
            )

            # --- Description (use same logic as reset_text_positions) ---
            desc_font = getattr(self, "card_template", {}).get("desc_font", ("Arial", 12))
            desc_x = self.card_template.get("desc_x", int(self.card_width * 0.10))
            desc_y = self.card_template.get("desc_y", getattr(self, "card_template", {}).get("desc_pos", (self.card_width // 2, int(self.card_height * 0.68)))[1] + 50)
            # Use the same as reset_text_positions:
            if not hasattr(self, "card_desc_pos") or not isinstance(self.card_desc_pos, list):
                self.card_desc_pos = [desc_x, desc_y]
            else:
                # If user moved, keep their position
                if self.card_desc_pos != [desc_x, desc_y]:
                    desc_x, desc_y = self.card_desc_pos
            desc_pos = [desc_x, desc_y]
            desc_width = self.card_template.get("desc_width", int(self.card_width * 0.80))
            self.card_desc_text_id = self.canvas.create_text(
                desc_pos[0], desc_pos[1],
                text=card_desc, font=desc_font,
                width=desc_width,
                anchor="nw",
                tags="carddesc"
            )
        else:
            # Ustal font i pozycję dla nazwy
            font = getattr(self, "card_template", {}).get("font", ("Arial", 18, "bold"))
            name_pos = getattr(self, "card_template", {}).get("name_pos", (self.card_width // 2, 50))
            if not hasattr(self, "card_name_pos") or not isinstance(self.card_name_pos, list):
                self.card_name_pos = list(name_pos)
            pos = self.card_name_pos
            self.card_name_text_id = self.canvas.create_text(
                pos[0], pos[1],
                text=card_name, font=font, tags="cardname"
            )

            # Ustal font i pozycję dla tytułu opisu
            subtitle_font = getattr(self, "card_template", {}).get("subtitle_font", ("Arial", 12, "italic"))
            subtitle_pos = getattr(self, "card_template", {}).get("subtitle_pos", (self.card_width // 2, 70))
            if not hasattr(self, "card_subtitle_pos") or not isinstance(self.card_subtitle_pos, list):
                self.card_subtitle_pos = list(subtitle_pos)
            sub_pos = self.card_subtitle_pos

            # --- Hide description title for Yu-Gi-Oh! ---
            if not template_name.startswith("Yu-Gi-Oh!"):
                self.card_subtitle_text_id = self.canvas.create_text(
                    sub_pos[0], sub_pos[1],
                    text=card_subtitle, font=subtitle_font, tags="cardsubtitle"
                )
            else:
                self.card_subtitle_text_id = None

            # Ustal font i pozycję dla opisu
            desc_font = getattr(self, "card_template", {}).get("desc_font", ("Arial", 12))
            # Default description position (a little to the bottom)
            if not hasattr(self, "card_desc_pos") or not isinstance(self.card_desc_pos, list):
                if template_name.startswith("Yu-Gi-Oh!"):
                    desc_x = self.card_template.get("desc_x", int(self.card_width * 0.10))
                    desc_y = self.card_template.get("desc_y", getattr(self, "card_template", {}).get("desc_pos", (self.card_width // 2, int(self.card_height * 0.68)))[1] + 30)
                    self.card_desc_pos = [desc_x, desc_y]
                else:
                    desc_x = self.card_template.get("desc_x", int(self.card_width * 0.10))
                    desc_y = self.card_template.get("desc_y", getattr(self, "card_template", {}).get("desc_pos", (self.card_width // 2, self.card_height - 40))[1])
                    self.card_desc_pos = [desc_x, desc_y]
            desc_pos = self.card_desc_pos
            desc_width = self.card_template.get("desc_width", int(self.card_width * 0.80))
            self.card_desc_text_id = self.canvas.create_text(
                desc_pos[0], desc_pos[1],
                text=card_desc, font=desc_font,
                width=desc_width,
                anchor="nw",
                tags="carddesc"
            )

        # --- Rysowanie tyłu karty ---
        self.back_canvas.create_rectangle(0, 0, self.card_width, self.card_height, fill=bg, outline=bg)
        if template_name.startswith("Magic") and self.magic_back_image:
            self.back_canvas.create_image(0, 0, anchor="nw", image=self.magic_back_image)
        elif template_name.startswith("Pokémon") and self.pokemon_back_image:
            self.back_canvas.create_image(0, 0, anchor="nw", image=self.pokemon_back_image)
        elif template_name.startswith("Yu-Gi-Oh!") and self.yugioh_back_image:
            self.back_canvas.create_image(0, 0, anchor="nw", image=self.yugioh_back_image)
        else:
            self.back_canvas.create_text(
                self.card_width // 2, self.card_height // 2,
                text="Tył karty", font=("Arial", 24, "bold"), fill="gray"
            )

        # --- Draw user image below text, above template image ---
        if self.user_image:
            img = self.user_image.resize(tuple(self.user_image_size), Image.LANCZOS)
            self.user_image_tk = ImageTk.PhotoImage(img)
            x, y = self.user_image_pos
            self.user_image_canvas_id = self.canvas.create_image(
                x, y, image=self.user_image_tk, anchor="center", tags="userimage"
            )
            # Draw resize indicator if needed
            if self._show_resize_indicator:
                bx, by = x + self.user_image_size[0] // 2, y + self.user_image_size[1] // 2
                self.canvas.create_rectangle(
                    bx - 8, by - 8, bx + 8, by + 8,
                    outline="red", fill="white", width=2, tags="resize_indicator"
                )
                self.canvas.create_line(
                    bx - 6, by + 6, bx + 6, by - 6, fill="red", width=2, tags="resize_indicator"
                )
        else:
            self.user_image_canvas_id = None

    def check_resize_hover(self, event):
        """Show resize indicator if hovering over bottom-right corner of image."""
        self._show_resize_indicator = False
        if self.user_image_canvas_id:
            x, y = self.user_image_pos
            w, h = self.user_image_size
            bx, by = x + w // 2, y + h // 2
            if abs(event.x - bx) < 15 and abs(event.y - by) < 15:
                self._show_resize_indicator = True
        self.update_preview()

    def start_move_text(self, event):
        template_name = getattr(self, "card_template", {}).get("name", "")
        # Yu-Gi-Oh! ATK/DEF move handled separately
        # Allow moving name and description (not ATK/DEF here)
        if hasattr(self, "card_name_pos"):
            dx_name = event.x - self.card_name_pos[0]
            dy_name = event.y - self.card_name_pos[1]
            if abs(dx_name) < 80 and abs(dy_name) < 20:
                self.text_dragging = "name"
                self._text_drag_offset = (dx_name, dy_name)
                return
        if hasattr(self, "card_desc_pos"):
            dx_desc = event.x - self.card_desc_pos[0]
            dy_desc = event.y - self.card_desc_pos[1]
            if abs(dx_desc) < 100 and abs(dy_desc) < 30:
                self.text_dragging = "desc"
                self._text_drag_offset = (dx_desc, dy_desc)
                return
        if hasattr(self, "card_subtitle_pos") and not template_name.startswith("Yu-Gi-Oh!"):
            dx_sub = event.x - self.card_subtitle_pos[0]
            dy_sub = event.y - self.card_subtitle_pos[1]
            if abs(dx_sub) < 80 and abs(dy_sub) < 20:
                self.text_dragging = "subtitle"
                self._text_drag_offset = (dx_sub, dy_sub)
                return
        self.text_dragging = False

    def move_text(self, event):
        if hasattr(self, "text_dragging") and self.text_dragging:
            dx, dy = self._text_drag_offset
            if self.text_dragging == "name":
                self.card_name_pos = [event.x - dx, event.y - dy]
            elif self.text_dragging == "subtitle":
                self.card_subtitle_pos = [event.x - dx, event.y - dy]
            elif self.text_dragging == "desc":
                self.card_desc_pos = [event.x - dx, event.y - dy]
            self.update_preview()

    def end_move_text(self, event):
        self.text_dragging = False

    def edit_text_box(self, event):
        # Determine which text is double-clicked
        items = self.canvas.find_withtag("current")
        if self.card_name_text_id in items:
            new = simpledialog.askstring("Edytuj nazwę", "Nowa nazwa karty:", initialvalue=self.card_name_var.get())
            if new is not None:
                self.card_name_var.set(new)
        elif self.card_subtitle_text_id in items:
            new = simpledialog.askstring("Edytuj tytuł", "Nowy tytuł opisu:", initialvalue=self.card_subtitle_var.get())
            if new is not None:
                self.card_subtitle_var.set(new)
        elif self.card_desc_text_id in items:
            new = simpledialog.askstring("Edytuj opis", "Nowy opis karty:", initialvalue=self.card_desc_var.get())
            if new is not None:
                self.card_desc_var.set(new)

    def reset_text_positions(self):
        template_name = getattr(self, "card_template", {}).get("name", "")
        # Reset name
        self.card_name_pos = list(getattr(self, "card_template", {}).get("name_pos", (self.card_width // 2, 50)))
        # Reset subtitle
        self.card_subtitle_pos = list(getattr(self, "card_template", {}).get("subtitle_pos", (self.card_width // 2, 70)))
        # Reset description and ATK/DEF only for Yu-Gi-Oh!
        if template_name.startswith("Yu-Gi-Oh!"):
            desc_x = self.card_template.get("desc_x", int(self.card_width * 0.10))
            desc_y = self.card_template.get("desc_y", getattr(self, "card_template", {}).get("desc_pos", (self.card_width // 2, int(self.card_height * 0.68)))[1] + 50)
            self.card_desc_pos = [desc_x, desc_y]
            self.atk_pos = [self.card_width - 85, self.card_height - 18]
            self.def_pos = [self.card_width - 35, self.card_height - 18]
        else:
            desc_x = self.card_template.get("desc_x", int(self.card_width * 0.10))
            desc_y = self.card_template.get("desc_y", getattr(self, "card_template", {}).get("desc_pos", (self.card_width // 2, self.card_height - 40))[1])
            self.card_desc_pos = [desc_x, desc_y]
        self.update_preview()

    def add_user_image(self):
        """Dodaje obraz użytkownika na kartę."""
        file_path = filedialog.askopenfilename(
            title="Wybierz obraz",
            filetypes=[("Obrazy", "*.png;*.jpg;*.jpeg")]
        )
        if file_path:
            try:
                self.user_image = Image.open(file_path)
                self.user_image_size = [min(self.card_width // 2, self.user_image.width), min(self.card_height // 2, self.user_image.height)]
                self.user_image_pos = [self.card_width // 2, self.card_height // 2]
                self.update_preview()
            except Exception as e:
                messagebox.showerror("Błąd", f"Nie można załadować obrazu:\n{e}")

    def start_image_action(self, event):
        """Start dragging or resizing the user image (left mouse button)."""
        if self.user_image_canvas_id:
            x, y = self.user_image_pos
            w, h = self.user_image_size
            bx, by = x + w // 2, y + h // 2
            if abs(event.x - bx) < 15 and abs(event.y - by) < 15:
                self._image_drag.update({"resizing": True, "x": event.x, "y": event.y})
            elif (x - w // 2 < event.x < x + w // 2) and (y - h // 2 < event.y < y + h // 2):
                self._image_drag.update({"moving": True, "x": event.x, "y": event.y})
            else:
                self._image_drag.update({"moving": False, "resizing": False})

    def move_or_resize_image(self, event):
        if self.user_image_canvas_id:
            if self._image_drag.get("moving"):
                dx = event.x - self._image_drag["x"]
                dy = event.y - self._image_drag["y"]
                self.user_image_pos[0] += dx
                self.user_image_pos[1] += dy
                self._image_drag["x"] = event.x
                self._image_drag["y"] = event.y
                self.update_preview()
            elif self._image_drag.get("resizing"):
                x, y = self.user_image_pos
                # Calculate new width and height
                new_w = max(10, abs(event.x - (x - self.user_image_size[0] // 2)) * 2)
                new_h = max(10, abs(event.y - (y - self.user_image_size[1] // 2)) * 2)
                # Limit to canvas size
                new_w = min(new_w, self.card_width)
                new_h = min(new_h, self.card_height)
                self.user_image_size = [new_w, new_h]
                self._image_drag["x"] = event.x
                self._image_drag["y"] = event.y
                self.update_preview()

    def end_image_action(self, event):
        self._image_drag["moving"] = False
        self._image_drag["resizing"] = False
        self._show_resize_indicator = False
        self.update_preview()

    def save_card(self):
        """Zapisuje kartę jako obraz"""
        self.root.update()
        self.canvas.postscript(file="card_template.ps", colormode="color")
        print("Karta została zapisana jako 'card_template.ps'")

    def open_project_on_startup(self):
        """Open or create a project at app launch."""
        projects = [f for f in os.listdir(self.library_dir) if f.endswith(".json")]
        if projects:
            choice = simpledialog.askstring(
                "Projekt", f"Dostępne projekty:\n" + "\n".join(projects) + "\n\nPodaj nazwę projektu do otwarcia lub nową:"
            )
        else:
            choice = simpledialog.askstring("Projekt", "Brak projektów. Podaj nazwę nowego projektu:")
        if self.project["cards"]:
            self.cards = self.project["cards"]
            for card in self.cards:
                display_name = card.get("name", "").strip() or "Karta"
                self.card_listbox.insert("end", display_name)
            self.selected_card_index = 0
            self.card_listbox.selection_set(0)
            self.card_listbox.activate(0)
            self.load_card_data(self.cards[0])

        if not choice:
            choice = "projekt_domyslny"
        if not choice.endswith(".json"):
            choice += ".json"
        self.project_path = os.path.join(self.library_dir, choice)
        if os.path.exists(self.project_path):
            with open(self.project_path, "r", encoding="utf-8") as f:
                self.project = json.load(f)
        else:
            self.project = {"name": choice.replace(".json", ""), "cards": []}
            self.save_project()

    def save_project(self):
        with open(self.project_path, "w", encoding="utf-8") as f:
            json.dump(self.project, f, ensure_ascii=False, indent=2)

    def save_card_to_project(self):
        """Save current card to project."""
        # Save all card data needed to recreate it
        card_data = {
            "template": self.card_template,
            "name": self.card_name_var.get(),
            "subtitle": self.card_subtitle_var.get(),
            "desc": self.card_desc_var.get(),
            "name_pos": self.card_name_pos,
            "subtitle_pos": self.card_subtitle_pos,
            "desc_pos": self.card_desc_pos,
            "user_image": None,
            "user_image_size": self.user_image_size if self.user_image else None,
            "user_image_pos": self.user_image_pos if self.user_image else None,
        }
        # Save user image as file if present
        if self.user_image:
            img_name = f"{self.project['name']}_card{len(self.project['cards'])}_img.png"
            img_path = os.path.join(self.library_dir, img_name)
            self.user_image.save(img_path)
            card_data["user_image"] = img_name
        self.project["cards"].append(card_data)
        self.save_project()
        messagebox.showinfo("Zapisano", "Karta została dodana do projektu.")

    def export_project_to_pdf(self):
        """Export all cards in project to a PDF, fitting them on pages."""
        if not pdfcanvas:
            messagebox.showerror("Brak biblioteki", "Zainstaluj reportlab: pip install reportlab")
            return
        if not self.project["cards"]:
            messagebox.showinfo("Brak kart", "Projekt nie zawiera żadnych kart.")
            return
        pdf_path = filedialog.asksaveasfilename(
            defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], title="Zapisz projekt jako PDF"
        )
        if not pdf_path:
            return

        c = pdfcanvas.Canvas(pdf_path, pagesize=A4)
        page_w, page_h = A4
        margin = 20
        x, y = margin, page_h - margin
        max_h_on_page = 0

        for card in self.project["cards"]:
            w, h = card["template"]["width"], card["template"]["height"]
            # If not enough space, start new row
            if x + w > page_w - margin:
                x = margin
                y -= max_h_on_page + margin
                max_h_on_page = 0
            # If not enough space vertically, new page
            if y - h < margin:
                c.showPage()
                x, y = margin, page_h - margin
                max_h_on_page = 0
            # Draw card image (render to temp file)
            img = self.render_card_to_image(card)
            img_path = os.path.join(self.library_dir, "_tmp_export_img.png")
            img.save(img_path)
            c.drawImage(img_path, x, y - h, width=w, height=h)
            x += w + margin
            max_h_on_page = max(max_h_on_page, h)
        c.save()
        messagebox.showinfo("Eksport zakończony", f"Projekt wyeksportowany do {pdf_path}")

    def render_card_to_image(self, card):
        """Render a card dict to a PIL image (for PDF export)."""
        from PIL import ImageDraw, ImageFont

        w, h = card["template"]["width"], card["template"]["height"]
        img = Image.new("RGB", (w, h), card["template"].get("bg", "#ffffff"))
        draw = ImageDraw.Draw(img)

        # Draw user image if present
        if card.get("user_image"):
            img_path = os.path.join(self.library_dir, card["user_image"])
            if os.path.exists(img_path):
                user_img = Image.open(img_path).resize(tuple(card.get("user_image_size", [100, 100])), Image.LANCZOS)
                ux, uy = card.get("user_image_pos", [w // 2, h // 2])
                img.paste(user_img, (int(ux - user_img.width // 2), int(uy - user_img.height // 2)), user_img.convert("RGBA"))

        # Draw text
        def get_font(font_tuple):
            try:
                return ImageFont.truetype(font_tuple[0] + ".ttf", font_tuple[1])
            except Exception:
                return ImageFont.load_default()

        # Name
        font = get_font(card["template"].get("font", ("Arial", 18, "bold")))
        draw.text(tuple(card["name_pos"]), card["name"], font=font, fill="black")
        # Subtitle
        if "subtitle_font" in card["template"]:
            font = get_font(card["template"].get("subtitle_font", ("Arial", 12, "italic")))
            draw.text(tuple(card["subtitle_pos"]), card.get("subtitle", ""), font=font, fill="black")
        # Desc
        font = get_font(card["template"].get("desc_font", ("Arial", 12)))
        desc_x = card["desc_pos"][0]
        desc_y = card["desc_pos"][1]
        draw.text((desc_x, desc_y), card.get("desc", ""), font=font, fill="black")

        return img

    # --- Moveable ATK/DEF handlers ---
    def start_move_atkdef(self, event):
        template_name = getattr(self, "card_template", {}).get("name", "")
        if template_name.startswith("Yu-Gi-Oh!"):
            # Check if click is near ATK
            if hasattr(self, "atk_pos"):
                dx_atk = event.x - self.atk_pos[0]
                dy_atk = event.y - self.atk_pos[1]
                if abs(dx_atk) < 30 and abs(dy_atk) < 15:
                    self.atkdef_dragging = "atk"
                    self._atkdef_drag_offset = (dx_atk, dy_atk)
                    return
            # Check if click is near DEF
            if hasattr(self, "def_pos"):
                dx_def = event.x - self.def_pos[0]
                dy_def = event.y - self.def_pos[1]
                if abs(dx_def) < 30 and abs(dy_def) < 15:
                    self.atkdef_dragging = "def"
                    self._atkdef_drag_offset = (dx_def, dy_def)
                    return
            self.atkdef_dragging = False

    def move_atkdef(self, event):
        if hasattr(self, "atkdef_dragging") and self.atkdef_dragging in ("atk", "def"):
            dx, dy = self._atkdef_drag_offset
            if self.atkdef_dragging == "atk":
                self.atk_pos = [event.x - dx, event.y - dy]
            elif self.atkdef_dragging == "def":
                self.def_pos = [event.x - dx, event.y - dy]
            self.update_preview()

    def end_move_atkdef(self, event):
        self.atkdef_dragging = False

    def handle_start_move(self, event):
        template_name = getattr(self, "card_template", {}).get("name", "")
        # First, try ATK/DEF (Yu-Gi-Oh!)
        if template_name.startswith("Yu-Gi-Oh!"):
            # Check ATK
            if hasattr(self, "atk_pos"):
                dx_atk = event.x - self.atk_pos[0]
                dy_atk = event.y - self.atk_pos[1]
                if abs(dx_atk) < 30 and abs(dy_atk) < 15:
                    self.atkdef_dragging = "atk"
                    self._atkdef_drag_offset = (dx_atk, dy_atk)
                    return
            # Check DEF
            if hasattr(self, "def_pos"):
                dx_def = event.x - self.def_pos[0]
                dy_def = event.y - self.def_pos[1]
                if abs(dx_def) < 30 and abs(dy_def) < 15:
                    self.atkdef_dragging = "def"
                    self._atkdef_drag_offset = (dx_def, dy_def)
                    return
        # If not ATK/DEF, try text fields
        self.atkdef_dragging = False
        self.start_move_text(event)

    def handle_move(self, event):
        if hasattr(self, "atkdef_dragging") and self.atkdef_dragging in ("atk", "def"):
            dx, dy = self._atkdef_drag_offset
            if self.atkdef_dragging == "atk":
                self.atk_pos = [event.x - dx, event.y - dy]
            elif self.atkdef_dragging == "def":
                self.def_pos = [event.x - dx, event.y - dy]
            self.update_preview()
        else:
            self.move_text(event)

    def handle_end_move(self, event):
        if hasattr(self, "atkdef_dragging") and self.atkdef_dragging:
            self.atkdef_dragging = False
        else:
            self.end_move_text(event)

    def add_card(self):
        card_data = self.get_current_card_data()
        self.cards.append(card_data)
        # Use card name or fallback to "Card X"
        display_name = card_data.get("name", "").strip() or f"Card {len(self.cards)}"
        self.card_listbox.insert("end", display_name)
        self.selected_card_index = len(self.cards) - 1
        self.card_listbox.selection_clear(0, "end")
        self.card_listbox.selection_set(self.selected_card_index)
        self.card_listbox.activate(self.selected_card_index)

    def edit_card(self):
        if self.selected_card_index is not None:
            self.cards[self.selected_card_index] = self.get_current_card_data()
            display_name = self.cards[self.selected_card_index].get("name", "").strip() or f"Card {self.selected_card_index+1}"
            self.card_listbox.delete(self.selected_card_index)
            self.card_listbox.insert(self.selected_card_index, display_name)
            self.card_listbox.selection_set(self.selected_card_index)
            self.card_listbox.activate(self.selected_card_index)

    def delete_card(self):
        if self.selected_card_index is not None:
            del self.cards[self.selected_card_index]
            self.card_listbox.delete(self.selected_card_index)
            self.selected_card_index = None
            # Optionally clear preview or load another card

    def on_card_select(self, event):
        selection = self.card_listbox.curselection()
        if selection:
            idx = selection[0]
            self.selected_card_index = idx
            card_data = self.cards[idx]
            self.load_card_data(card_data)

    def get_current_card_data(self):
        # Collect all relevant card data for saving
        return {
            "name": self.card_name_var.get(),
            "subtitle": self.card_subtitle_var.get(),
            "desc": self.card_desc_var.get(),
            "atk": self.card_atk_var.get() if hasattr(self, "card_atk_var") else "",
            "def": self.card_def_var.get() if hasattr(self, "card_def_var") else "",
            "template": getattr(self, "card_template", {}).get("name", ""),
            "name_pos": getattr(self, "card_name_pos", None),
            "subtitle_pos": getattr(self, "card_subtitle_pos", None),
            "desc_pos": getattr(self, "card_desc_pos", None),
            "atk_pos": getattr(self, "atk_pos", None),
            "def_pos": getattr(self, "def_pos", None),
            # Add more fields as needed (user image, etc.)
        }

    def load_card_data(self, card_data):
        # Set all fields from card_data
        self.card_name_var.set(card_data.get("name", ""))
        self.card_subtitle_var.set(card_data.get("subtitle", ""))
        self.card_desc_var.set(card_data.get("desc", ""))
        if hasattr(self, "card_atk_var"):
            self.card_atk_var.set(card_data.get("atk", ""))
        if hasattr(self, "card_def_var"):
            self.card_def_var.set(card_data.get("def", ""))
        self.card_name_pos = card_data.get("name_pos", [self.card_width // 2, 50])
        self.card_subtitle_pos = card_data.get("subtitle_pos", [self.card_width // 2, 70])
        self.card_desc_pos = card_data.get("desc_pos", [int(self.card_width * 0.10), int(self.card_height * 0.68) + 50])
        self.atk_pos = card_data.get("atk_pos", [self.card_width - 85, self.card_height - 18])
        self.def_pos = card_data.get("def_pos", [self.card_width - 35, self.card_height - 18])

        # Set template and load background if needed
        if "template" in card_data and isinstance(card_data["template"], dict):
            self.card_template = card_data["template"]
            template_name = self.card_template.get("name", "")
            if template_name.startswith("Magic"):
                self.load_magic_bg()
            elif template_name.startswith("Pokémon"):
                self.load_pokemon_bg()
            elif template_name.startswith("Yu-Gi-Oh!"):
                self.load_yugioh_bg()
            else:
                self.magic_bg_image = None
                self.pokemon_bg_image = None
                self.yugioh_bg_image = None

        self.update_preview()

    def extract_project(self):
        # Ask for directory
        out_dir = filedialog.askdirectory(title="Choose directory to extract project")
        if not out_dir:
            return
        # Save all cards as images and a project file
        for idx, card_data in enumerate(self.cards):
            # Set current card data for rendering
            self.load_card_data(card_data)
            # Save preview as image
            self.save_card_preview(os.path.join(out_dir, f"card_{idx+1}.png"))
        # Save backgrounds if needed
        self.save_backgrounds(out_dir)
        messagebox.showinfo("Extract Project", "Project extracted successfully.")

    def save_card_preview(self, filepath):
        # Save the current canvas as an image (implement as needed)
        self.canvas.postscript(file=filepath + ".ps", colormode='color')
        # Optionally convert .ps to .png using PIL
        try:
            from PIL import Image
            img = Image.open(filepath + ".ps")
            img.save(filepath)
            os.remove(filepath + ".ps")
        except Exception:
            pass

    def save_backgrounds(self, out_dir):
        # Save all background images used in the project
        if hasattr(self, "magic_bg_image") and self.magic_bg_image:
            self.magic_bg_image._PhotoImage__photo.write(os.path.join(out_dir, "magic_bg.png"), format="png")
        if hasattr(self, "pokemon_bg_image") and self.pokemon_bg_image:
            self.pokemon_bg_image._PhotoImage__photo.write(os.path.join(out_dir, "pokemon_bg.png"), format="png")
        if hasattr(self, "yugioh_bg_image") and self.yugioh_bg_image:
            self.yugioh_back_image._PhotoImage__photo.write(os.path.join(out_dir, "yugioh_bg.png"), format="png")

    def add_card(self):
        card_data = self.get_current_card_data()
        self.cards.append(card_data)
        # Use card name or fallback to "Card X"
        display_name = card_data.get("name", "").strip() or f"Card {len(self.cards)}"
        self.card_listbox.insert("end", display_name)
        self.selected_card_index = len(self.cards) - 1
        self.card_listbox.selection_clear(0, "end")
        self.card_listbox.selection_set(self.selected_card_index)
        self.card_listbox.activate(self.selected_card_index)

    def edit_card(self):
        if self.selected_card_index is not None:
            self.cards[self.selected_card_index] = self.get_current_card_data()
            display_name = self.cards[self.selected_card_index].get("name", "").strip() or f"Card {self.selected_card_index+1}"
            self.card_listbox.delete(self.selected_card_index)
            self.card_listbox.insert(self.selected_card_index, display_name)
            self.card_listbox.selection_set(self.selected_card_index)
            self.card_listbox.activate(self.selected_card_index)

    def extract_project(self):
        from tkinter import filedialog, messagebox
        import os

        out_dir = filedialog.askdirectory(title="Choose directory to extract project")
        if not out_dir:
            return

        # Ask export format
        export_type = messagebox.askquestion("Export as PDF?", "Do you want to export all cards as a PDF file?\n(Yes = PDF, No = PNG images)")
        if export_type == "yes":
            self.export_cards_to_pdf(out_dir)
        else:
            for idx, card_data in enumerate(self.cards):
                self.load_card_data(card_data)
                self.save_card_preview(os.path.join(out_dir, f"card_{idx+1}.png"))
            self.save_backgrounds(out_dir)
            messagebox.showinfo("Extract Project", "Project extracted successfully.")

    def export_cards_to_pdf(self, out_dir):
        if pdfcanvas is None:
            messagebox.showerror("PDF Export", "ReportLab is not installed. Please install it to export PDF.")
            return

        import os
        from PIL import Image

        # Save all cards as temporary PNGs first
        temp_images = []
        for idx, card_data in enumerate(self.cards):
            self.load_card_data(card_data)
            temp_path = os.path.join(out_dir, f"_temp_card_{idx+1}.png")
            self.save_card_preview(temp_path)
            temp_images.append(temp_path)

        # Prepare PDF
        pdf_path = os.path.join(out_dir, "cards_project.pdf")
        c = pdfcanvas.Canvas(pdf_path, pagesize=A4)
        page_width, page_height = A4

        # Get card size in pixels and convert to points (1 pt = 1/72 inch)
        card_w_px, card_h_px = self.card_width, self.card_height
        dpi = 96  # Tkinter canvas default
        card_w_pt = card_w_px * 72 / dpi
        card_h_pt = card_h_px * 72 / dpi

        # Arrange cards on page
        margin = 20
        x = margin
        y = page_height - card_h_pt - margin
        cards_per_row = int((page_width - margin) // (card_w_pt + margin))
        cards_per_col = int((page_height - margin) // (card_h_pt + margin))
        cards_per_page = cards_per_row * cards_per_col
        count = 0

        for idx, img_path in enumerate(temp_images):
            if count and count % cards_per_page == 0:
                c.showPage()
                x = margin
                y = page_height - card_h_pt - margin

            c.drawImage(img_path, x, y, width=card_w_pt, height=card_h_pt)
            x += card_w_pt + margin
            if (idx + 1) % cards_per_row == 0:
                x = margin
                y -= card_h_pt + margin
            count += 1

        c.save()

        # Remove temp images
        for img_path in temp_images:
            try:
                os.remove(img_path)
            except Exception:
                pass

        messagebox.showinfo("PDF Export", f"PDF exported to:\n{pdf_path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = CardGeneratorApp(root)
    root.mainloop()
