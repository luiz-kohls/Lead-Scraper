from customtkinter import CTkLabel, CTkProgressBar, CTkToplevel


class ProgressBarScreen(CTkToplevel):
    def __init__(self, title: str, size: int):
        super().__init__()
        self.size = size
        self.color_white = "#FFFFFF"
        self.color_copper = "#D9601A"
        self.color_carbon = "#0A0A0A"

        width = 600
        height = 180
        self.configure(width=width, height=height, fg_color=self.color_white)
        self.resizable(True, True)
        self.title(title)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.focus()
        self.after(2000, lambda: self.focus())

        self.title_label = CTkLabel(
            self,
            text=title,
            text_color=self.color_carbon,
            font=("Segoe UI", 16, "bold"),
        )
        self.title_label.grid(row=0, column=0, padx=20, pady=(18, 8), sticky="w")

        self.progressBar = CTkProgressBar(
            self,
            orientation="horizontal",
            width=375,
            height=22,
            fg_color="#EEEEEE",
            progress_color=self.color_copper,
        )
        self.progressBar.grid(row=1, column=0, padx=20, pady=(0, 16), sticky="ew")

        self.progressCount = 0
        self.progressBar.set(self.progressCount)

    def increase(self):
        self.progressCount += float(1/self.size)
        if self.check_ended():
            self.destroy()
        else:
            self.progressBar.set(self.progressCount)
        self.update()

    def change_title(self, title: str):
        self.title_label.configure(text=title)

    def check_ended(self):
        return self.progressCount >= 1 or self.progressCount >= 1-(1/self.size)


if __name__ == '__main__':
    pg = ProgressBarScreen('Teste', 10)
    pg.bind("<Button-1>", lambda event: pg.increase())
    pg.mainloop()
