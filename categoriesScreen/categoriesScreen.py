import customtkinter as ctk
from data_base.cursorActions.categorieTable import categories
from tkinter import ttk, messagebox

# ألوان كتجي من الـ theme (الوضع الداكن، الفهرس 1)
theme = ctk.ThemeManager.theme
accentColor = theme["CTkButton"]["fg_color"][1]
hoverColor = theme["CTkButton"]["hover_color"][1]
cardColor = theme["CTkFrame"]["top_fg_color"][1]
baseColor = theme["CTkFrame"]["fg_color"][1]
borderColor = theme["CTkEntry"]["border_color"][1]


class catScreen(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.cat_db = categories()
        self.selectedId = None
        self.hoverItem = None
        self.msgJob = None

        self.columnconfigure(0, weight=0)     # بطاقة النموذج
        self.columnconfigure(1, weight=1)     # بطاقة الجدول
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=1)

        # ====== header =========
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 5), sticky="ew")
        self.header.columnconfigure(0, weight=1)

        self.title_label = ctk.CTkLabel(self.header, text="Catégories", text_color=accentColor,
                                        font=("Impact", 28, "bold"))
        self.title_label.grid(row=0, column=0, sticky="w")

        self.subtitle = ctk.CTkLabel(self.header, text="Gérez les catégories de vos produits",
                                     text_color=("gray40", "gray60"), font=("Segoe UI", 13))
        self.subtitle.grid(row=1, column=0, sticky="w")

        self.countChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color=accentColor)
        self.countChip.grid(row=0, column=1, rowspan=2, sticky="e")
        self.countLabel = ctk.CTkLabel(self.countChip, text="0 catégorie",
                                       text_color="white", font=("Segoe UI", 13, "bold"))
        self.countLabel.pack(padx=16, pady=6)

        # ====== form card (left) =========
        self.formCard = ctk.CTkFrame(self, corner_radius=15)
        self.formCard.grid(row=1, column=0, padx=(10, 5), pady=(5, 10), sticky="ns")
        self.formCard.columnconfigure(0, weight=1)

        ctk.CTkLabel(self.formCard, text="Nom de la catégorie",
                     font=("Segoe UI", 13, "bold")).grid(row=0, column=0, padx=15, pady=(18, 4), sticky="w")
        self.nameEntry = ctk.CTkEntry(self.formCard, placeholder_text="ex : Boissons", width=260,
                                      height=36, fg_color="transparent", border_width=2)
        self.nameEntry.grid(row=1, column=0, padx=15, sticky="ew")

        ctk.CTkLabel(self.formCard, text="Description",
                     font=("Segoe UI", 13, "bold")).grid(row=2, column=0, padx=15, pady=(14, 4), sticky="w")
        self.descEntry = ctk.CTkEntry(self.formCard, placeholder_text="Description (optionnelle)",
                                      width=260, height=36, fg_color="transparent", border_width=2)
        self.descEntry.grid(row=3, column=0, padx=15, sticky="ew")

        # ========= all the buttons =======
        self.addBtn = ctk.CTkButton(self.formCard, text="Ajouter", height=38,
                                    font=ctk.CTkFont("monospace", 14, "bold"),
                                    command=self.addCategories)
        self.addBtn.grid(row=4, column=0, padx=15, pady=(22, 6), sticky="ew")

        self.updateBtn = ctk.CTkButton(self.formCard, text="Modifier", height=38,
                                       fg_color="transparent", border_width=2,
                                       border_color=accentColor, hover_color=hoverColor,
                                       text_color=("gray10", "gray90"),
                                       font=ctk.CTkFont("monospace", 14, "bold"),
                                       command=self.updateCategory)
        self.updateBtn.grid(row=5, column=0, padx=15, pady=6, sticky="ew")

        self.deleteBtn = ctk.CTkButton(self.formCard, text="Supprimer", height=38,
                                       fg_color="#b03a2e", hover_color="#922b21",
                                       font=ctk.CTkFont("monospace", 14, "bold"),
                                       command=self.deleteCategory)
        self.deleteBtn.grid(row=6, column=0, padx=15, pady=6, sticky="ew")

        self.newBtn = ctk.CTkButton(self.formCard, text="Nouveau", height=32,
                                    fg_color="transparent", hover_color=("gray75", "gray30"),
                                    text_color=("gray30", "gray70"),
                                    command=self.clearForm)
        self.newBtn.grid(row=7, column=0, padx=15, pady=(6, 4), sticky="ew")

        # رسالة النجاح أو الخطأ
        self.statusLabel = ctk.CTkLabel(self.formCard, text="", font=("Segoe UI", 12),
                                        wraplength=250, justify="left")
        self.statusLabel.grid(row=8, column=0, padx=15, pady=(6, 15), sticky="w")

        # ====== table card (right) =========
        self.tableCard = ctk.CTkFrame(self, corner_radius=15)
        self.tableCard.grid(row=1, column=1, padx=(5, 10), pady=(5, 10), sticky="nsew")
        self.tableCard.columnconfigure(0, weight=1)
        self.tableCard.rowconfigure(1, weight=1)

        self.searchBar = ctk.CTkFrame(self.tableCard, fg_color="transparent")
        self.searchBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 10), sticky="ew")
        self.searchBar.columnconfigure(0, weight=1)

        self.search = ctk.CTkEntry(self.searchBar, placeholder_text="Search by name ...",
                                   height=36, corner_radius=18, fg_color="transparent", border_width=2)
        self.search.grid(row=0, column=0, padx=(0, 8), sticky="ew")

        self.search_btn = ctk.CTkButton(self.searchBar, text="Search", width=90, height=36,
                                        corner_radius=18, font=ctk.CTkFont("monospace", 14, "bold"),
                                        command=self.searchCategory)
        self.search_btn.grid(row=0, column=1, padx=(0, 8))

        self.resetBtn = ctk.CTkButton(self.searchBar, text="X", width=36, height=36, corner_radius=18,
                                      fg_color="transparent", border_width=2, border_color=borderColor,
                                      hover_color=("gray75", "gray30"), text_color=("gray10", "gray90"),
                                      command=self.resetSearch)
        self.resetBtn.grid(row=0, column=2)

        # ====== the table =========
        self.table = ttk.Treeview(self.tableCard, columns=("id", "nom", "description"),
                                  show="headings")
        self.table.heading("id", text="ID")
        self.table.heading("nom", text="Nom")
        self.table.heading("description", text="Description")
        self.table.column("id", width=60, anchor="center")
        self.table.column("nom", width=180)
        self.table.column("description", width=300)
        self.table.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")

        self.scroll = ctk.CTkScrollbar(self.tableCard, command=self.table.yview)
        self.scroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.table.configure(yscrollcommand=self.scroll.set)

        # ألوان الصفوف: متناوبة + hover
        self.table.tag_configure("even", background=baseColor)
        self.table.tag_configure("odd", background=cardColor)
        self.table.tag_configure("hover", background=hoverColor)

        # ====== events & effects =========
        self.table.bind("<<TreeviewSelect>>", self.onSelect)
        self.table.bind("<Motion>", self.onHover)
        self.table.bind("<Leave>", self.onLeave)
        self.search.bind("<Return>", lambda event: self.searchCategory())

        for entry in (self.nameEntry, self.descEntry, self.search):
            self.focusEffect(entry)

        self.refresh()

    # ============ effects ============
    def focusEffect(self, entry):
        entry.bind("<FocusIn>", lambda e: entry.configure(border_color=accentColor))
        entry.bind("<FocusOut>", lambda e: entry.configure(border_color=borderColor))

    def zebraTag(self, item):
        return "odd" if self.table.index(item) % 2 else "even"

    def restoreRow(self, item):
        if item and self.table.exists(item):
            self.table.item(item, tags=(self.zebraTag(item),))

    def onHover(self, event):
        item = self.table.identify_row(event.y)
        if item == self.hoverItem:
            return
        self.restoreRow(self.hoverItem)
        self.hoverItem = item or None
        if item and item not in self.table.selection():
            self.table.item(item, tags=("hover",))

    def onLeave(self, event):
        self.restoreRow(self.hoverItem)
        self.hoverItem = None

    def showMessage(self, text, ok=True):
        if self.msgJob:
            self.after_cancel(self.msgJob)
        self.statusLabel.configure(text=text, text_color="#2ecc71" if ok else "#e74c3c")
        self.msgJob = self.after(3000, lambda: self.statusLabel.configure(text=""))

    def destroy(self):
        # نلغيو الـ after باش ما يوقعش خطأ ملي نبدلو الشاشة
        if self.msgJob:
            self.after_cancel(self.msgJob)
        super().destroy()

    # ============ data ============
    def refresh(self, keyword=""):
        self.selectedId = None
        self.hoverItem = None

        for item in self.table.get_children():
            self.table.delete(item)

        if keyword:
            rows = self.cat_db.searchCategories(keyword)
        else:
            rows = self.cat_db.getCategories()

        for i, row in enumerate(rows):
            tag = "odd" if i % 2 else "even"
            self.table.insert("", "end", values=(row[0], row[1], row[2] or ""), tags=(tag,))

        n = len(rows)
        self.countLabel.configure(text=f"{n} catégorie{'s' if n > 1 else ''}")

        # def to clean the entrys
    def clearForm(self):
        self.nameEntry.delete(0, "end")
        self.descEntry.delete(0, "end")
        self.table.selection_remove(*self.table.selection())
        self.selectedId = None

          # --------def to insert enfo in the form whene we choice the line
    def onSelect(self, evnt):
        selection = self.table.selection()

        if not selection:
            return

        values = self.table.item(selection[0], "values")
        self.selectedId = int(values[0])

        self.nameEntry.delete(0, "end")
        self.nameEntry.insert(0, values[1])
        self.descEntry.delete(0, "end")
        self.descEntry.insert(0, values[2] or "")

        # -------- def add to  insert new  data
    def addCategories(self):
        name = self.nameEntry.get().strip()
        desc = self.descEntry.get().strip()
        if not name:
            self.showMessage("Entrez le nom de la catégorie.", ok=False)
            return
        if self.cat_db.addCategorie(name, desc):
            self.clearForm()
            self.refresh()
            self.showMessage("Catégorie ajoutée.")
        else:
            self.showMessage("Échec de l'ajout.", ok=False)

          #--------- def to update the form when a category is selected
    def updateCategory(self):
        if self.selectedId is None:
            self.showMessage("Sélectionnez une catégorie.", ok=False)
            return
        name = self.nameEntry.get().strip()
        desc = self.descEntry.get().strip()
        if not name:
            self.showMessage("Entrez le nom de la catégorie.", ok=False)
            return

        if self.cat_db.updateCategorie(self.selectedId, name, desc):
            self.clearForm()
            self.refresh()
            self.showMessage("Catégorie modifiée.")
        else:
            self.showMessage("Échec de la modification.", ok=False)

          #------------ def to delete a category is selected
    def deleteCategory(self):
        if self.selectedId is None:
            self.showMessage("Sélectionnez une catégorie.", ok=False)
            return
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this category?"):
            if self.cat_db.deleteCategorie(self.selectedId):
                self.clearForm()
                self.refresh()
                self.showMessage("Catégorie supprimée.")
            else:
                self.showMessage("Suppression impossible (produits liés ?).", ok=False)

          #------------ def for the search button
    def searchCategory(self):
        keyword = self.search.get().strip()
        self.refresh(keyword)

    def resetSearch(self):
        self.search.delete(0, "end")
        self.refresh()