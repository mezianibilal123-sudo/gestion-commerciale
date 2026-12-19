import customtkinter as ctk
from tkinter import ttk

from data_base.connect import Database

from dashboardScreen.dashboardScreen import dashScreen
from categoriesScreen.categoriesScreen import catScreen
from produitsScreen.produitsScreen import proScreen
from stockScreen.stockScreen import StockScreen
from commandesScreen.commandesScreen import comScreen
from facturesScreen.facturesScreen import factScreen
from ventesScreen.ventesScreen import ventScreen
from clientsScreen.clientScreen import clientScreen
from analysisScreen.analysisScreen import anaScreen



ctk.set_appearance_mode("dark")            
ctk.set_default_color_theme("dark-blue")  

root = ctk.CTk()
root.geometry("1200x700")


frameColor = ctk.ThemeManager.theme["CTkFrame"]["fg_color"][1]
buttonColor = ctk.ThemeManager.theme["CTkButton"]["fg_color"][1]
hoverColor = ctk.ThemeManager.theme["CTkButton"]["hover_color"][1]
textColor = ctk.ThemeManager.theme["CTkLabel"]["text_color"][1]

style = ttk.Style()
style.theme_use("clam")

style.configure("Treeview",
                        background=frameColor,
                        foreground=textColor,
                        fieldbackground=frameColor,
                        rowheight=30,
                        font=("Segoe UI", 18))

style.configure("Treeview.Heading",
                        background=buttonColor,
                        foreground=textColor,
                        font=("Segoe UI", 14, "bold"))
style.map("Treeview.Heading",
          background=[('active', hoverColor)],
          foreground=[('active', textColor)])

style.map("Treeview",
                  background=[("selected", buttonColor)],
                  foreground=[("selected", textColor)])

db = Database()
conn = db.connect()

      # --- create all the tables in the gestion_stock database
db.categorieTable()
db.produitTable()
db.clientTable()
db.commandeTable()
db.ligne_commandeTable()
db.factureTable()
db.mouvement_stockTable()




root.columnconfigure(0, weight=0)
root.columnconfigure(1, weight=1)
root.rowconfigure(0, weight=0)
root.rowconfigure(1, weight=1)


leftFrame = ctk.CTkFrame(root, width=200, corner_radius=12)
leftFrame.grid(row=1, column=0, sticky="ns", padx=(10, 5), pady=(5, 10))
leftFrame.grid_propagate(False)

rightFrame = ctk.CTkFrame(root, corner_radius=12)
rightFrame.grid(row=1, column=1, sticky="nsew")

rightFrame.columnconfigure(0, weight=1)   
rightFrame.rowconfigure(0, weight=1)


def cleanRigthScreen():
    for content in rightFrame.winfo_children():
        content.destroy()


#========= left frame content =======

def dashboardEvent():
    cleanRigthScreen()
    global rightcontent
    rightcontent = dashScreen(rightFrame)
    rightcontent.grid(row=0, column=0, sticky="nsew")

    #firet button in the lift side
def categoriesEvent():
    cleanRigthScreen()
    global rightcontent
    rightcontent = catScreen(rightFrame)
    rightcontent.grid(row=0, column=0, sticky="nsew")

    #second button in the left side
def produitsEvent():
    cleanRigthScreen()
    global rightcontent
    rightcontent = proScreen(rightFrame)
    rightcontent.grid(row=0, column=0, sticky="nsew")

def stockEvent():
    cleanRigthScreen()
    global rightcontent
    rightcontent = StockScreen(rightFrame)
    rightcontent.grid(row=0, column=0, sticky="nsew")

def clintEvent():
    cleanRigthScreen()
    global rightcontent
    rightcontent = clientScreen(rightFrame)
    rightcontent.grid(row=0, column=0, sticky="nsew")

def commandesEvent():
    cleanRigthScreen()
    global rightcontent
    rightcontent = comScreen(rightFrame)
    rightcontent.grid(row=0, column=0, sticky="nsew")

def facturesEvent():
    cleanRigthScreen()
    global rightcontent
    rightcontent = factScreen(rightFrame)
    rightcontent.grid(row=0, column=0, sticky="nsew")

def ventesEvent():
    cleanRigthScreen()
    global rightcontent
    rightcontent = ventScreen(rightFrame)
    rightcontent.grid(row=0, column=0, sticky="nsew")

def analysisEvent():
    cleanRigthScreen()
    global rightcontent
    rightcontent = anaScreen(rightFrame)
    rightcontent.grid(row=0, column=0, sticky="nsew")


leftFrame.columnconfigure(0, weight=1)

titel = ctk.CTkLabel(leftFrame, text="gestion\ncommerciale", font=("Impact", 20, "bold"), text_color=buttonColor)
titel.grid( row=0, column=0, padx = 10, pady = (10, 30))

        # ----- all the left buttons ------

buttonDash = ctk.CTkButton(leftFrame,
    text="dashboard",
    fg_color="transparent",
    font=ctk.CTkFont("monospace", 14, "bold"),
    command=dashboardEvent)
buttonDash.grid(row=1, column=0, pady=(30, 10))

button1 = ctk.CTkButton(
    leftFrame,
    text="catégories",
    fg_color="transparent",
    font=ctk.CTkFont("monospace", 14, "bold"),
    command = categoriesEvent
    )
button1.grid(row=2, column=0, pady=(30,10))

button2 = ctk.CTkButton(leftFrame,
    text="produits",
    fg_color="transparent",
    font=ctk.CTkFont("monospace", 14, "bold"),
    command = produitsEvent
    )
button2.grid(row=3, column=0, pady=10)

button3 = ctk.CTkButton(leftFrame,
    text="stock",
    fg_color="transparent",
    font=ctk.CTkFont("monospace", 14, "bold"),
    command=stockEvent)
button3.grid(row=4, column=0, pady=10)

buttonClient = ctk.CTkButton(leftFrame,
    text="clients",
    fg_color="transparent",
    font=ctk.CTkFont("monospace", 14, "bold"),
    command=clintEvent)
buttonClient.grid(row=5, column=0, pady=10)

button4 = ctk.CTkButton(leftFrame,
    text="commandes",
    fg_color="transparent",
    font=ctk.CTkFont("monospace", 14, "bold"),
    command=commandesEvent)
button4.grid(row=6, column=0, pady=10)

button5 = ctk.CTkButton(leftFrame,
    text="factures",
    fg_color="transparent",
    font=ctk.CTkFont("monospace", 14, "bold"),
    command=facturesEvent)
button5.grid(row=7, column=0, pady=10)

button6 = ctk.CTkButton(leftFrame,
    text="ventes",
    fg_color="transparent",
    font=ctk.CTkFont("monospace", 14, "bold"),
    command=ventesEvent)
button6.grid(row=8, column=0, pady=10)

buttonAna = ctk.CTkButton(leftFrame,
    text="analysis",
    fg_color="transparent",
    font=ctk.CTkFont("monospace", 14, "bold"),
    command=analysisEvent)
buttonAna.grid(row=9, column=0, pady=10)

dashboardEvent()
root.mainloop()
db.close()
