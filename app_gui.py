import os
import time
from datetime import datetime
from tkinter import filedialog, messagebox

import customtkinter as ctk

from ProgressBarScreen import ProgressBarScreen
from main import caminhos_padrao, processar_empresas, verificar_arquivos


ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

COLOR_WHITE = "#FFFFFF"
COLOR_COPPER = "#D9601A"
COLOR_CARBON = "#0A0A0A"
COLOR_SOFT = "#F7F7F7"
COLOR_BORDER = "#D9D9D9"


class LeadScraperApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Lead Scraper - Interface")
        self._configure_responsive_window()
        self.minsize(760, 500)
        self.configure(fg_color=COLOR_WHITE)

        self.progress_screen = None
        self.last_ui_refresh = 0.0
        self.current_stage_started_at = None
        self.current_stage_title = ""
        self.process_started_at = None

        input_padrao, template_padrao, output_padrao = caminhos_padrao()

        self.input_var = ctk.StringVar(value=os.path.abspath(input_padrao))
        self.template_var = ctk.StringVar(value=os.path.abspath(template_padrao))
        self.output_var = ctk.StringVar(value=os.path.abspath(output_padrao))
        self.status_var = ctk.StringVar(value="Pronto para executar")

        self._build_layout()
        self._bind_updates()
        self.bind("<Configure>", self._on_window_resize)

    def _configure_responsive_window(self):
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        width = min(1100, max(760, screen_w - 80))
        height = min(760, max(500, screen_h - 120))

        pos_x = max(0, (screen_w - width) // 2)
        pos_y = max(0, (screen_h - height) // 2)
        self.geometry(f"{width}x{height}+{pos_x}+{pos_y}")

    def _build_layout(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, corner_radius=0, fg_color=COLOR_CARBON)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header,
            text="Lead Scraper",
            font=ctk.CTkFont("Segoe UI", 28, "bold"),
            text_color=COLOR_WHITE,
        )
        title.grid(row=0, column=0, padx=28, pady=(22, 4), sticky="w")

        subtitle = ctk.CTkLabel(
            header,
            text="Selecione os arquivos de entrada, template e saida antes de rodar.",
            font=ctk.CTkFont("Segoe UI", 14),
            text_color=COLOR_WHITE,
        )
        subtitle.grid(row=1, column=0, padx=28, pady=(0, 18), sticky="w")

        body = ctk.CTkScrollableFrame(
            self,
            corner_radius=18,
            fg_color=COLOR_SOFT,
            scrollbar_button_color=COLOR_COPPER,
            scrollbar_button_hover_color="#B44D15",
        )
        body.grid(row=1, column=0, padx=26, pady=20, sticky="nsew")
        body.grid_columnconfigure(0, weight=1)
        self.body_scroll = body

        self._add_picker_row(
            parent=body,
            row=0,
            title="Arquivo do Apollo (CSV)",
            var=self.input_var,
            button_text="Selecionar input",
            command=self.select_input_file,
        )

        self._add_picker_row(
            parent=body,
            row=1,
            title="Arquivo template, Não necessário mexer (CSV)",
            var=self.template_var,
            button_text="Selecionar template",
            command=self.select_template_file,
        )

        self._add_picker_row(
            parent=body,
            row=2,
            title="Arquivo de output (CSV)",
            var=self.output_var,
            button_text="Selecionar output",
            command=self.select_output_file,
        )

        action_frame = ctk.CTkFrame(body, fg_color="transparent")
        action_frame.grid(row=3, column=0, padx=18, pady=(14, 12), sticky="ew")
        action_frame.grid_columnconfigure(0, weight=1)

        self.fast_mode_var = ctk.BooleanVar(value=False)
        fast_mode = ctk.CTkCheckBox(
            action_frame,
            text="Modo rapido (reduz somente o delay entre buscas; pode aumentar risco de bloqueio)",
            variable=self.fast_mode_var,
            text_color=COLOR_CARBON,
            fg_color=COLOR_COPPER,
            hover_color="#B44D15",
            border_color=COLOR_COPPER,
            checkmark_color=COLOR_WHITE,
        )
        fast_mode.grid(row=0, column=0, sticky="w", pady=(0, 10))

        self.run_button = ctk.CTkButton(
            action_frame,
            text="Executar processamento completo",
            font=ctk.CTkFont("Segoe UI", 16, "bold"),
            height=48,
            corner_radius=12,
            fg_color=COLOR_COPPER,
            hover_color="#B44D15",
            text_color=COLOR_WHITE,
            command=self.run_processing,
        )
        self.run_button.grid(row=1, column=0, sticky="ew")

        status_frame = ctk.CTkFrame(body, fg_color=COLOR_WHITE, corner_radius=12)
        status_frame.grid(row=4, column=0, padx=18, pady=(6, 18), sticky="ew")
        status_frame.grid_columnconfigure(0, weight=1)
        status_frame.grid_rowconfigure(2, weight=1)

        status_title = ctk.CTkLabel(
            status_frame,
            text="Status",
            font=ctk.CTkFont("Segoe UI", 13, "bold"),
            text_color=COLOR_CARBON,
        )
        status_title.grid(row=0, column=0, padx=14, pady=(10, 2), sticky="w")

        self.status_label = ctk.CTkLabel(
            status_frame,
            textvariable=self.status_var,
            font=ctk.CTkFont("Consolas", 12),
            text_color=COLOR_CARBON,
            wraplength=860,
            justify="left",
        )
        self.status_label.grid(row=1, column=0, padx=14, pady=(0, 6), sticky="w")

        self.log_box = ctk.CTkTextbox(
            status_frame,
            height=220,
            corner_radius=10,
            border_width=1,
            border_color=COLOR_BORDER,
            fg_color=COLOR_SOFT,
            text_color=COLOR_CARBON,
            scrollbar_button_color=COLOR_COPPER,
            scrollbar_button_hover_color="#B44D15",
            font=ctk.CTkFont("Consolas", 11),
            wrap="word",
        )
        self.log_box.grid(row=2, column=0, padx=14, pady=(0, 12), sticky="nsew")
        self.log_box.insert("end", "[INFO] Log de processamento iniciado.\n")
        self.log_box.configure(state="disabled")
        self._bind_mousewheel_to_body_scroll(body)

    def _add_picker_row(self, parent, row, title, var, button_text, command):
        frame = ctk.CTkFrame(parent, fg_color=COLOR_WHITE, corner_radius=12)
        frame.grid(row=row, column=0, padx=18, pady=10, sticky="ew")
        frame.grid_columnconfigure(0, weight=1)

        label = ctk.CTkLabel(
            frame,
            text=title,
            font=ctk.CTkFont("Segoe UI", 15, "bold"),
            text_color=COLOR_CARBON,
        )
        label.grid(row=0, column=0, padx=14, pady=(12, 8), sticky="w")

        entry = ctk.CTkEntry(
            frame,
            textvariable=var,
            height=38,
            font=ctk.CTkFont("Consolas", 12),
            border_color=COLOR_BORDER,
            fg_color=COLOR_SOFT,
            text_color=COLOR_CARBON,
        )
        entry.grid(row=1, column=0, padx=(14, 10), pady=(0, 10), sticky="ew")

        button = ctk.CTkButton(
            frame,
            text=button_text,
            width=170,
            height=38,
            command=command,
            fg_color=COLOR_COPPER,
            hover_color="#B44D15",
            text_color=COLOR_WHITE,
        )
        button.grid(row=1, column=1, padx=(0, 14), pady=(0, 10), sticky="e")

        filename_label = ctk.CTkLabel(
            frame,
            text=self._file_hint(var.get()),
            font=ctk.CTkFont("Segoe UI", 12),
            text_color=COLOR_CARBON,
            wraplength=790,
            justify="left",
        )
        filename_label.grid(row=2, column=0, columnspan=2, padx=14, pady=(0, 12), sticky="w")

        setattr(self, f"hint_{row}", filename_label)

    def _bind_updates(self):
        self.input_var.trace_add("write", lambda *_: self._update_hint(0, self.input_var.get()))
        self.template_var.trace_add("write", lambda *_: self._update_hint(1, self.template_var.get()))
        self.output_var.trace_add("write", lambda *_: self._update_hint(2, self.output_var.get()))

    @staticmethod
    def _file_hint(path):
        if not path:
            return "Nenhum arquivo selecionado"
        return f"Selecionado: {os.path.basename(path)} | {path}"

    def _update_hint(self, row, path):
        label = getattr(self, f"hint_{row}")
        label.configure(text=self._file_hint(path))

    def _append_log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"[{timestamp}] {message}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _bind_mousewheel_to_body_scroll(self, widget):
        for child in widget.winfo_children():
            # O log ja possui rolagem propria; nao vincular para evitar conflito.
            if child is self.log_box:
                continue

            child.bind("<MouseWheel>", self._on_body_mousewheel, add="+")
            child.bind("<Button-4>", self._on_body_mousewheel, add="+")
            child.bind("<Button-5>", self._on_body_mousewheel, add="+")

            if child.winfo_children():
                self._bind_mousewheel_to_body_scroll(child)

    def _on_body_mousewheel(self, event):
        canvas = getattr(self.body_scroll, "_parent_canvas", None)
        if canvas is None:
            return

        if hasattr(event, "delta") and event.delta:
            step = -1 if event.delta > 0 else 1
        elif getattr(event, "num", None) == 4:
            step = -1
        else:
            step = 1

        canvas.yview_scroll(step, "units")

    def select_input_file(self):
        path = filedialog.askopenfilename(
            title="Selecionar arquivo de input",
            filetypes=[("CSV", "*.csv"), ("Todos os arquivos", "*.*")],
            initialdir=os.path.dirname(self.input_var.get()) or os.getcwd(),
        )
        if path:
            self.input_var.set(path)

    def select_template_file(self):
        path = filedialog.askopenfilename(
            title="Selecionar arquivo template",
            filetypes=[("CSV", "*.csv"), ("Todos os arquivos", "*.*")],
            initialdir=os.path.dirname(self.template_var.get()) or os.getcwd(),
        )
        if path:
            self.template_var.set(path)

    def select_output_file(self):
        current_path = self.output_var.get()
        path = filedialog.asksaveasfilename(
            title="Selecionar arquivo de output",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv"), ("Todos os arquivos", "*.*")],
            initialdir=os.path.dirname(current_path) or os.getcwd(),
            initialfile=os.path.basename(current_path) or "decisores.csv",
        )
        if path:
            self.output_var.set(path)

    def _close_progress(self):
        if self.progress_screen and self.progress_screen.winfo_exists():
            self.progress_screen.destroy()
        self.progress_screen = None

    def run_processing(self):
        input_csv = self.input_var.get().strip()
        template_csv = self.template_var.get().strip()
        output_csv = self.output_var.get().strip()

        erros = verificar_arquivos(input_csv, template_csv, output_csv)
        if erros:
            messagebox.showerror(
                "Arquivos invalidos",
                "Nao foi possivel iniciar porque ha problemas com os arquivos:\n\n"
                + "\n".join(erros),
            )
            self._append_log("[ERRO] Validacao de arquivos falhou.")
            return

        self.run_button.configure(state="disabled")
        self.status_var.set("Iniciando processamento...")
        self.process_started_at = time.time()
        self.current_stage_started_at = None
        self.current_stage_title = ""
        self.last_ui_refresh = 0.0

        self._append_log("[INFO] Processamento iniciado")
        self._append_log(f"[INFO] Input: {input_csv}")
        self._append_log(f"[INFO] Template: {template_csv}")
        self._append_log(f"[INFO] Output: {output_csv}")

        use_fast_mode = self.fast_mode_var.get()
        delay_ms = 800 if use_fast_mode else None
        links_por_empresa = None
        if use_fast_mode:
            self._append_log("[INFO] Modo rapido ativado: reduz somente GOOGLE_DELAY_MS para 800")

        self.update_idletasks()

        try:
            def on_stage(stage_key, total, title):
                if self.current_stage_started_at is not None and self.current_stage_title:
                    duracao = time.time() - self.current_stage_started_at
                    self._append_log(f"[INFO] {self.current_stage_title} concluida em {duracao:.1f}s")

                self.current_stage_started_at = time.time()
                self.current_stage_title = title
                self._close_progress()
                self.progress_screen = ProgressBarScreen(title=title, size=max(1, total))
                self.progress_screen.lift()
                self.progress_screen.focus_force()
                self.status_var.set(title)
                self._append_log(f"[INFO] Iniciando {title} | total previsto: {total}")
                self._throttled_refresh(force=True)

            def on_progress(stage_key, current, total, nome):
                if self.progress_screen and self.progress_screen.winfo_exists():
                    self.progress_screen.increase()

                elapsed_stage = 0.0
                eta = 0.0
                if self.current_stage_started_at is not None and current > 0:
                    elapsed_stage = time.time() - self.current_stage_started_at
                    taxa = elapsed_stage / current
                    eta = max(0.0, (total - current) * taxa)

                self.status_var.set(
                    f"{stage_key}: {current}/{total} | atual: {nome} | "
                    f"etapa: {elapsed_stage:.1f}s | ETA etapa: {eta:.1f}s"
                )

                if current == 1 or current == total or current % 5 == 0:
                    percentual = (current / total) * 100 if total else 100
                    self._append_log(
                        f"[PROGRESSO] {stage_key}: {current}/{total} ({percentual:.1f}%) | "
                        f"empresa: {nome} | ETA etapa: {eta:.1f}s"
                    )

                self._throttled_refresh(force=(current == total))

            self._append_log("[INFO] Iniciando pipeline de scraping...")

            caminho_saida, total_linhas = processar_empresas(
                input_csv=input_csv,
                template_csv=template_csv,
                output_csv=output_csv,
                progress_callback=on_progress,
                stage_callback=on_stage,
                use_tqdm=False,
                google_delay_ms=delay_ms,
                links_por_empresa=links_por_empresa,
            )

            if self.current_stage_started_at is not None and self.current_stage_title:
                duracao = time.time() - self.current_stage_started_at
                self._append_log(f"[INFO] {self.current_stage_title} concluida em {duracao:.1f}s")

            total_segundos = time.time() - self.process_started_at if self.process_started_at else 0.0
            self._close_progress()
            self.status_var.set(
                f"Concluido: {total_linhas} linha(s) geradas em {caminho_saida} | tempo total: {total_segundos:.1f}s"
            )
            self._append_log(f"[SUCESSO] Finalizado em {total_segundos:.1f}s")
            self._append_log(f"[SUCESSO] Arquivo gerado: {caminho_saida}")
            self._append_log(f"[SUCESSO] Total de linhas: {total_linhas}")
            messagebox.showinfo(
                "Processamento finalizado",
                f"Arquivo gerado com sucesso:\n{caminho_saida}\n\n"
                f"Total de linhas: {total_linhas}\n"
                f"Tempo total: {total_segundos:.1f}s",
            )
        except Exception as exc:
            self._close_progress()
            self.status_var.set("Falha no processamento")
            self._append_log(f"[ERRO] {exc}")
            messagebox.showerror("Erro", str(exc))
        finally:
            self.run_button.configure(state="normal")

    def _throttled_refresh(self, force=False):
        now = time.time()
        if force or (now - self.last_ui_refresh) >= 0.15:
            self.update_idletasks()
            self.last_ui_refresh = now

    def _on_window_resize(self, _event):
        width = max(480, self.winfo_width() - 120)
        self.status_label.configure(wraplength=width)


def main():
    app = LeadScraperApp()
    app.mainloop()


if __name__ == "__main__":
    main()
