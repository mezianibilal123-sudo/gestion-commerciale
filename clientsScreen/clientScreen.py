import customtkinter as ctk
from tkinter import ttk

theme = ctk.ThemeManager.theme
accentColor = theme["CTkButton"]["fg_color"][1]
hoverColor = theme["CTkButton"]["hover_color"][1]
cardColor = theme["CTkFrame"]["top_fg_color"][1]
baseColor = theme["CTkFrame"]["fg_color"][1]
borderColor = theme["CTkEntry"]["border_color"][1]

class clientScreen(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)

    #============= the parent frame config ==========
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=1)

    #======= the header =========

        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.grid(row=0, column=0, columnspan=2, padx=15, pady=(15,5), sticky="ew")
        self.header.columnconfigure(0, weight=1)
        
        self.title = ctk.CTkLabel(self.header, text="Clients", text_color=accentColor,
                                 font=("Impact", 28, "bold"))
        self.title.grid(row=0, column=0, sticky="w")
        self.subtitle = ctk.CTkLabel(self.header, text="Manage your customers and their contact details",
                                     text_color=("gray40", "gray60"), font=("Segoe UI", 13))
        self.subtitle.grid(row=1, column=0, sticky="w")

        self.countChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color=accentColor)
        self.countChip.grid(row=0, column=1, rowspan=2, sticky="e")
        self.countLabel = ctk.CTkLabel(self.countChip, text="4 clients", text_color="white", # will be modified dynamically
                                       font=("Segoe UI", 13, "bold"))
        self.countLabel.pack(padx=16, pady=6)

    #========= the left card =============
        self.cardform = ctk.CTkFrame(self, fg_color=cardColor, corner_radius=15)
        self.cardform.grid(row=1, column=0, padx=15, pady=15, sticky="ns")
        self.cardform.columnconfigure(0, weight=1)
        
        self.crdTitle = ctk.CTkLabel(self.cardform, text="Client Details", text_color=accentColor, font=("Segoe UI", 16, "bold"))
        self.crdTitle.grid(row=0, column=0, padx=15, pady=(18,4), sticky = 'w')

        ctk.CTkLabel(self.cardform, text="Name",
                     font=("Segoe UI", 12, "bold")).grid(row=1, column=0, padx=15, pady=(10, 2), sticky="w")
        self.nameEntry = ctk.CTkEntry(self.cardform, placeholder_text="ex: Ahmed Benali", width=280,
                                      height=36, fg_color="transparent", border_width=2)
        self.nameEntry.grid(row=2, column=0, padx=15, sticky="ew")

        ctk.CTkLabel(self.cardform, text="phone",
                    font=("Segoe UI", 12, "bold")).grid(row=3, column=0, padx=15, pady=(10, 2), sticky="w")
        self.phoneEntry = ctk.CTkEntry(self.cardform, placeholder_text="ex: 0612345678", width= 280,
                                       height=36, fg_color="transparent", border_width=2)
        self.phoneEntry.grid(row=4, column=0, padx=15, pady=(10, 2), sticky="ew")
        ctk.CTkLabel(self.cardform, text="Email",
                     font=("Segoe UI", 12, "bold")).grid(row=5, column=0, padx=15, pady=(10, 2), sticky="w")
        self.emailEntry = ctk.CTkEntry(self.cardform, placeholder_text="ex: ahmed@mail.com", width=280,
                                       height=36, fg_color="transparent", border_width=2)
        self.emailEntry.grid(row=6, column=0, padx=15, sticky="ew")

        ctk.CTkLabel(self.cardform, text="Address",
                     font=("Segoe UI", 12, "bold")).grid(row=7, column=0, padx=15, pady=(10, 2), sticky="w")
        self.addressEntry = ctk.CTkEntry(self.cardform, placeholder_text="ex: 12 Rue Hassan II, Tétouan",
                                         width=280, height=36, fg_color="transparent", border_width=2)
        self.addressEntry.grid(row=8, column=0, padx=15, sticky="ew")

                # ========= all the buttons =======
        self.addBtn = ctk.CTkButton(self.cardform, text="Add", height=38,
                                    font=ctk.CTkFont("monospace", 14, "bold"))
        self.addBtn.grid(row=9, column=0, padx=15, pady=(22, 6), sticky="ew")

        self.updateBtn = ctk.CTkButton(self.cardform, text="Update", height=38,
                                       fg_color="transparent", border_width=2,
                                       border_color=accentColor, hover_color=hoverColor,
                                       text_color=("gray10", "gray90"),
                                       font=ctk.CTkFont("monospace", 14, "bold"))
        self.updateBtn.grid(row=10, column=0, padx=15, pady=6, sticky="ew")

        self.deleteBtn = ctk.CTkButton(self.cardform, text="Delete", height=38,
                                       fg_color="#b03a2e", hover_color="#922b21",
                                       font=ctk.CTkFont("monospace", 14, "bold"))
        self.deleteBtn.grid(row=11, column=0, padx=15, pady=6, sticky="ew")

        self.newBtn = ctk.CTkButton(self.cardform, text="New", height=32,
                                    fg_color="transparent", hover_color=("gray75", "gray30"),
                                    text_color=("gray30", "gray70"))
        self.newBtn.grid(row=12, column=0, padx=15, pady=(6, 18), sticky="ew")

         # ====== table card  =========

        self.tableCard = ctk.CTkLabel(self, corner_radius=15)
        self.tableCard.grid(row=1, column=1, padx=15, pady=15, sticky="nsew")
        self.tableCard.columnconfigure(0, weight=1)
        self.tableCard.rowconfigure(0, weight=0)
        self.tableCard.rowconfigure(1, weight=1)

        self.searchBar = ctk.CTkFrame(self.tableCard, fg_color="transparent", corner_radius=15)
        self.searchBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 30), sticky="ew")
        self.searchBar.columnconfigure(0, weight=1)

        self.search = ctk.CTkEntry(self.searchBar, placeholder_text="search by name, phone or email ...",
                                   height=36, corner_radius=18, fg_color="transparent", border_width=2)
        self.search.grid(row=0, column=0, padx=(0, 8), sticky="ew")

        self.searchBtn = ctk.CTkButton(self.searchBar, text="Search", width=90, height=36,
                                       corner_radius=18, font=ctk.CTkFont("monospace", 14, "bold"))
        self.searchBtn.grid(row=0, column=1, padx=(0, 8))

        self.resetBtn = ctk.CTkButton(self.searchBar, text="X", width=36, height=36, corner_radius=18,
                                      fg_color="transparent", border_width=2, border_color=borderColor,
                                      hover_color=("gray75", "gray30"), text_color=("gray10", "gray90"))
        self.resetBtn.grid(row=0, column=2)

                # ====== the table =========
        self.table = ttk.Treeview(self.tableCard,
                                  columns=("id", "nom", "telephone", "email", "adresse"),
                                  show="headings")
        self.table.heading("id", text="ID")
        self.table.heading("nom", text="Name")
        self.table.heading("telephone", text="Phone")
        self.table.heading("email", text="Email")
        self.table.heading("adresse", text="Address")
        self.table.column("id", width=50, anchor="center", stretch=False)
        self.table.column("nom", width=180)
        self.table.column("telephone", width=120, anchor="center")
        self.table.column("email", width=200)
        self.table.column("adresse", width=240)
        self.table.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")

        self.scroll = ctk.CTkScrollbar(self.tableCard, command=self.table.yview)
        self.scroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.table.configure(yscrollcommand=self.scroll.set)

        # ====== ألوان الصفوف (zebra) =========
        self.table.tag_configure("even", background=baseColor)
        self.table.tag_configure("odd", background=cardColor)

        # ====== بيانات تجريبية (للشكل فقط) =========
        sampleRows = [
            (1, "Ahmed Benali", "0612345678", "ahmed@mail.com", "12 Rue Hassan II, Tétouan"),
            (2, "Sara El Idrissi", "0698765432", "sara@mail.com", "Av. Mohammed V, Tanger"),
            (3, "Youssef Amrani", "0655443322", "", "Quartier Safir, Tétouan"),
            (4, "Client comptoir", "", "", ""),
        ]
        for i, row in enumerate(sampleRows):
            self.table.insert("", "end", values=row, tags=("odd" if i % 2 else "even",))
