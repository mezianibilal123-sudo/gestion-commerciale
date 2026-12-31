def makeSearchable(combo, getItems, placeholder, onPick=None):
    """
    Turn a CTkComboBox into a type-to-search list.

    combo       : the CTkComboBox
    getItems    : function returning {text shown in the list: text used for searching}
    placeholder : text displayed when nothing is selected
    onPick      : optional function(text) called when the text changes
    """

    def findMatches():
        typed = combo.get()
        words = [] if typed == placeholder else typed.strip().lower().split()
        # keep the items that contain every typed word
        return [shown for shown, haystack in getItems().items()
                if all(word in haystack.lower() for word in words)]

    def onFocus(event):
        if combo.get() == placeholder:
            combo.set("")
        combo.configure(values=list(getItems()) or ["no match"])

    def onKey(event):
        if event.keysym in ("Return", "Tab"):
            return
        combo.configure(values=findMatches() or ["no match"])
        if onPick:
            onPick(combo.get())            # unknown text resets the form

    def onEnter(event):
        matches = findMatches()
        if matches:
            combo.set(matches[0])
            if onPick:
                onPick(matches[0])         # set() does not trigger the combo command

    combo.configure(state="normal")
    combo.bind("<FocusIn>", onFocus)
    combo.bind("<KeyRelease>", onKey)
    combo.bind("<Return>", onEnter)