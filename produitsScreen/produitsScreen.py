import customtkinter as ctk
from tkinter import ttk, messagebox

from data_base.cursorActions.categorieTable import categories
from produitsScreen.productDb import ProductDb

# theme 
theme = ctk.ThemeManager.theme
accentColor = theme["CTkButton"]["fg_color"][1]
hoverColor = theme["CTkButton"]["hover_color"][1]
cardColor = theme["CTkFrame"]["top_fg_color"][1]
baseColor = theme["CTkFrame"]["fg_color"][1]
borderColor = theme["CTkEntry"]["border_color"][1]


class proScreen(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.catDb = categories()
        self.proDb = ProductDb()
        self.catMap = {}
        self.selectedId = None
        self.hoverItem = None
        self.rowStatus = {}
        self.msgJob = None

        # ================ all the frame configure here : ====================
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=0)
        self.rowconfigure(2, weight=1)

        # ------------------ header ---------------
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="ew")
        self.header.columnconfigure(0, weight=1)

        self.title = ctk.CTkLabel(self.header, text="Produits", text_color=accentColor,
                                  font=("Impact", 28, "bold"))
        self.title.grid(row=0, column=0, sticky="w")

        self.subtitle = ctk.CTkLabel(self.header, text="Gérez vos produits et surveillez le stock",
                                     text_color=("gray40", "gray60"), font=("Segoe UI", 13))
        self.subtitle.grid(row=1, column=0, sticky="w")

        self.countChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color=accentColor)
        self.countChip.grid(row=0, column=1, rowspan=2, padx=(0, 8), sticky="e")
        self.countLabel = ctk.CTkLabel(self.countChip, text="0 produit", text_color="white",
                                       font=("Segoe UI", 13, "bold"))
        self.countLabel.pack(padx=16, pady=6)

        self.alertChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color="#b03a2e")
        self.alertChip.grid(row=0, column=2, rowspan=2, sticky="e")
        self.alertLabel = ctk.CTkLabel(self.alertChip, text="0 en alerte", text_color="white",
                                       font=("Segoe UI", 13, "bold"))
        self.alertLabel.pack(padx=16, pady=6)

        # --------------- form card ------------------
        self.form = ctk.CTkFrame(self, corner_radius=15)
        self.form.grid(row=1, column=0, padx=10, pady=5, sticky="ew")
        for c in range(4):
            self.form.columnconfigure(c, weight=1)

        # the first line:  reference, designation, categorie
        self.reference = self.field(self.form, "Référence", "ex : P001", 0, 0)
        self.designation = self.field(self.form, "Désignation", "ex : Jus d'orange 1L", 0, 1)

        ctk.CTkLabel(self.form, text="Catégorie", font=("Segoe UI", 12, "bold")
                     ).grid(row=0, column=2, columnspan=2, padx=8, pady=(10, 2), sticky="w")
        self.catNames = self.bringCategories()     # list of categories name by the def in buttom
        self.categorie = ctk.CTkComboBox(self.form, values=self.catNames if self.catNames else ["aucune categories"],
                                         state="readonly", height=36, border_width=2)
        self.categorie.set("Catégorie")
        self.categorie.grid(row=1, column=2, columnspan=2, padx=8, sticky="ew")

        # the second line: prices and quantities
        self.prix_achat = self.field(self.form, "Prix d'achat", "0.00", 2, 0)
        self.prix_vente = self.field(self.form, "Prix de vente", "0.00", 2, 1)
        self.quantite_stock = self.field(self.form, "Quantité en stock", "0", 2, 2)
        self.seuil_alerte = self.field(self.form, "Seuil d'alerte", "0", 2, 3)

        # ----> buttons---
        self.btnBar = ctk.CTkFrame(self.form, fg_color="transparent")
        self.btnBar.grid(row=4, column=0, columnspan=4, padx=8, pady=(16, 4), sticky="ew")
        for c in range(4):
            self.btnBar.columnconfigure(c, weight=1)

        self.addBtn = ctk.CTkButton(self.btnBar, text="Ajouter", height=38,
                                    font=ctk.CTkFont("monospace", 14, "bold"), command=self.addBntRun)
        self.addBtn.grid(row=0, column=0, padx=4, sticky="ew")

        self.updateBtn = ctk.CTkButton(self.btnBar, text="Modifier", height=38,
                                       border_width=2, border_color=accentColor,
                                       hover_color=hoverColor, text_color=("gray10", "gray90"),
                                       font=ctk.CTkFont("monospace", 14, "bold"), command=self.updateBntRun)
        self.updateBtn.grid(row=0, column=1, padx=4, sticky="ew")

        self.deleteBtn = ctk.CTkButton(self.btnBar, text="Supprimer", height=38,
                                       fg_color="#b03a2e", hover_color="#922b21",
                                       font=ctk.CTkFont("monospace", 14, "bold"), command=self.deleteBntRun)
        self.deleteBtn.grid(row=0, column=2, padx=4, sticky="ew")

        self.newBtn = ctk.CTkButton(self.btnBar, text="Nouveau", height=38,
                                    hover_color=("gray75", "gray30"),
                                    text_color=("gray30", "gray70"), command=self.clearForm)
        self.newBtn.grid(row=0, column=3, padx=4, sticky="ew")

        # message success or error
        self.statusLabel = ctk.CTkLabel(self.form, text="", font=("Segoe UI", 12))
        self.statusLabel.grid(row=5, column=0, columnspan=4, padx=12, pady=(4, 12), sticky="w")

        # --------------- table card ------------------
        self.tableCard = ctk.CTkFrame(self, corner_radius=15)
        self.tableCard.grid(row=2, column=0, padx=10, pady=(5, 10), sticky="nsew")
        self.tableCard.columnconfigure(0, weight=1)
        self.tableCard.rowconfigure(1, weight=1)

        self.searchBar = ctk.CTkFrame(self.tableCard, fg_color="transparent")
        self.searchBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 10), sticky="ew")
        self.searchBar.columnconfigure(0, weight=1)

        self.search = ctk.CTkEntry(self.searchBar, placeholder_text="search by product name",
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

        # -----> the table ------
        self.table = ttk.Treeview(self.tableCard,
                                  columns=("id", "reference", "designation", "prix_achat", "prix_vente",
                                           "quantite_stock", "seuil_alerte", "categorie"),
                                  show="headings")
        self.table.heading("id", text="ID")
        self.table.heading("reference", text="Reference")
        self.table.heading("designation", text="Designation")
        self.table.heading("prix_achat", text="Prix d'achat")
        self.table.heading("prix_vente", text="Prix de vente")
        self.table.heading("quantite_stock", text="Stock")
        self.table.heading("seuil_alerte", text="Seuil")
        self.table.heading("categorie", text="Catégorie")
        self.table.column("id", width=50, anchor="center", stretch=False)
        self.table.column("reference", width=110)
        self.table.column("designation", width=220)
        self.table.column("prix_achat", width=110, anchor="center")
        self.table.column("prix_vente", width=110, anchor="center")
        self.table.column("quantite_stock", width=80, anchor="center")
        self.table.column("seuil_alerte", width=80, anchor="center")
        self.table.column("categorie", width=140)
        self.table.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")

        self.scroll = ctk.CTkScrollbar(self.tableCard, command=self.table.yview)
        self.scroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.table.configure(yscrollcommand=self.scroll.set)

        # ألوان الصفوف: zebra + hover + حالة المخزون
        self.table.tag_configure("even", background=baseColor)
        self.table.tag_configure("odd", background=cardColor)
        self.table.tag_configure("hover", background=hoverColor)
        self.table.tag_configure("low", foreground="#f39c12")
        self.table.tag_configure("out", foreground="#e74c3c")

        # ====== events & effects =========
        self.table.bind("<<TreeviewSelect>>", self.onSelectd)
        self.table.bind("<Motion>", self.onHover)
        self.table.bind("<Leave>", self.onLeave)
        self.search.bind("<Return>", lambda event: self.searchCategory())
        self.focusEffect(self.search)

        self.refresh()

    # ============ helpers ============
    def field(self, parent, label, placeholder, row, col):
        ctk.CTkLabel(parent, text=label, font=("Segoe UI", 12, "bold")
                     ).grid(row=row, column=col, padx=8, pady=(10, 2), sticky="w")
        entry = ctk.CTkEntry(parent, placeholder_text=placeholder, height=36,
                             fg_color="transparent", border_width=2)
        entry.grid(row=row + 1, column=col, padx=8, sticky="ew")
        self.focusEffect(entry)
        return entry

    # ============ effects ============
    def focusEffect(self, entry):
        entry.bind("<FocusIn>", lambda e: entry.configure(border_color=accentColor))
        entry.bind("<FocusOut>", lambda e: entry.configure(border_color=borderColor))

    def stockStatus(self, stock, seuil):
        try:
            stock, seuil = int(stock), int(seuil)
        except (TypeError, ValueError):
            return ""
        if stock <= 0:
            return "out"
        if stock <= seuil:
            return "low"
        return ""

    def tagsFor(self, item, hover=False):
        base = "hover" if hover else ("odd" if self.table.index(item) % 2 else "even")
        status = self.rowStatus.get(item, "")
        return (base, status) if status else (base,)

    def onHover(self, event):
        item = self.table.identify_row(event.y) or None
        if item == self.hoverItem:
            return
        if self.hoverItem and self.table.exists(self.hoverItem):
            self.table.item(self.hoverItem, tags=self.tagsFor(self.hoverItem))
        self.hoverItem = item
        if item and item not in self.table.selection():
            self.table.item(item, tags=self.tagsFor(item, hover=True))

    def onLeave(self, event):
        if self.hoverItem and self.table.exists(self.hoverItem):
            self.table.item(self.hoverItem, tags=self.tagsFor(self.hoverItem))
        self.hoverItem = None

    def showMessage(self, text, ok=True):
        if self.msgJob:
            self.after_cancel(self.msgJob)
        self.statusLabel.configure(text=text, text_color="#2ecc71" if ok else "#e74c3c")
        self.msgJob = self.after(3000, lambda: self.statusLabel.configure(text=""))

    def destroy(self):
        if self.msgJob:
            self.after_cancel(self.msgJob)
        super().destroy()

    # ============ data ============
    def refresh(self, keyword=""):
        self.selectedId = None
        self.hoverItem = None
        self.rowStatus = {}

        for itms in self.table.get_children():
            self.table.delete(itms)

        if keyword:
            products = self.proDb.searchPro(keyword)
        else:
            products = self.proDb.getPro()

        alerts = 0
        for i, product in enumerate(products):
            status = self.stockStatus(product[5], product[6])   # stock, seuil
            if status:
                alerts += 1
            zebra = "odd" if i % 2 else "even"
            item = self.table.insert("", "end", values=product,
                                     tags=(zebra, status) if status else (zebra,))
            self.rowStatus[item] = status

        n = len(products)
        self.countLabel.configure(text=f"{n} produit{'s' if n > 1 else ''}")
        self.alertLabel.configure(text=f"{alerts} en alerte")

    # كتفرغ الخانات فقط (ما كتلمس التحديد) -> كتستعملها onSelectd
    def clearFields(self):
        self.reference.delete(0, "end")
        self.designation.delete(0, "end")
        self.prix_achat.delete(0, "end")
        self.prix_vente.delete(0, "end")
        self.seuil_alerte.delete(0, "end")
        self.quantite_stock.delete(0, "end")
        self.categorie.set("Catégorie")

    # كتفرغ الخانات وكتلغي التحديد -> كتستعملها الأزرار
    def clearForm(self):
        self.clearFields()
        self.table.selection_remove(*self.table.selection())
        self.selectedId = None

    def searchCategory(self):
        kayWord = self.search.get().strip()
        if kayWord:
            self.refresh(kayWord)
        else:
            self.refresh()

    def resetSearch(self):
        self.search.delete(0, "end")
        self.refresh()

    def readForm(self):
        """كيقرا الخانات ويرجع tuple، ولا None إلا كان فيها مشكل"""
        catId = self.catMap.get(self.categorie.get())
        reference = self.reference.get().strip()
        designation = self.designation.get().strip()
        if not reference or not designation or not catId:
            self.showMessage("Référence, désignation et catégorie sont obligatoires.", ok=False)
            return None
        try:
            prixAchat = float(self.prix_achat.get().replace(",", "."))
            prixVente = float(self.prix_vente.get().replace(",", "."))
            stock = int(self.quantite_stock.get())
            seuil = int(self.seuil_alerte.get())
        except ValueError:
            self.showMessage("Prix, stock et seuil doivent être des nombres.", ok=False)
            return None
        return reference, designation, prixAchat, prixVente, seuil, stock, catId

    def addBntRun(self):
        data = self.readForm()
        if data is None:
            return
        reference, designation, prixAchat, prixVente, seuil, stock, catId = data
        ok = self.proDb.addPro(
            reference=reference,
            designation=designation,
            prix_achat=prixAchat,
            prix_vente=prixVente,
            seuil_alerte=seuil,
            quantite_stock=stock,
            id_categorie=catId,
        )
        if ok:
            self.clearForm()
            self.refresh()
            self.showMessage("Produit ajouté.")
        else:
            self.showMessage("Échec de l'ajout (référence déjà utilisée ?).", ok=False)
    def updateBntRun(self):
        if self.selectedId is None:
            self.showMessage("Sélectionnez un produit.", ok=False)
            return
        data = self.readForm()
        if data is None:
            return
        reference, designation, prixAchat, prixVente, seuil, stock, catId = data
        ok = self.proDb.UpdatePro(
        self.selectedId,
        newReference=reference,
        newDesignation=designation,
        newPrixV=prixVente,
        newPrixCH=prixAchat,
        newStock=stock,
        newSeuil=seuil,
        newCategories=catId,)
        if ok:
            self.clearForm()
            self.refresh()
            self.showMessage("Produit modifié.")
        else:
            self.showMessage("Échec de la modification.", ok=False)

    def deleteBntRun(self):
        if self.selectedId is None:
            self.showMessage("Sélectionnez un produit.", ok=False)
            return
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this product?"):
            if self.proDb.proDelete(self.selectedId):
                self.clearForm()
                self.refresh()
                self.showMessage("Produit supprimé.")
            else:
                self.showMessage("Échec de la suppression.", ok=False)

    # def for bring the categories
    def bringCategories(self):
        self.catMap = {}
        for row in self.catDb.getCategories():
            self.catMap[row[1]] = row[0]
        return list(self.catMap.keys())

    def onSelectd(self, evnt):
        selected = self.table.selection()
        if not selected:
            return
        values = self.table.item(selected[0], "values")
        self.clearFields()                  # بدل clearForm، وبلا selection_set
        self.selectedId = int(values[0])
        self.reference.insert(0, values[1])
        self.designation.insert(0, values[2])
        self.prix_achat.insert(0, values[3])
        self.prix_vente.insert(0, values[4])
        self.quantite_stock.insert(0, values[5])
        self.seuil_alerte.insert(0, values[6])
        self.categorie.set(values[7])