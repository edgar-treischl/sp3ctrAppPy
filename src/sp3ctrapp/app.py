# ---- Imports ----
from shiny import App, Inputs, Outputs, Session, ui, reactive, render
from pathlib import Path
import emoji
import os
from dotenv import load_dotenv

from sp3ctrapp.moduleAbout import about_ui, about_server
from sp3ctrapp.moduleOverview import overview_ui, overview_server
from sp3ctrapp.moduleValidation import validation_ui, validation_server
from sp3ctrapp.moduleVariables import variables_ui, variables_server
from sp3ctrapp.moduleClass import class_ui, class_server
from sp3ctrapp.moduleLabels import labels_ui, labels_server
from sp3ctrapp.moduleDiff import diff_ui, diff_server
from sp3ctrapp.modulePipe import pipe_ui, pipe_server

# ---- DEV MODE ----
DEVMODE = True  # Set to False before shipping!


# Get base directory and load .env
base_dir = Path(__file__).resolve().parent.parent.parent
env_path = base_dir / ".env"
try:
    load_dotenv(dotenv_path=env_path)
except Exception as e:
    print(f"Failed to load .env: {e}")

# Access 
USERS = {
    "admin": os.getenv("ADMIN_PAT"),
    "stefan": os.getenv("STEFAN_PAT")
}

# Validate user
def validate_user(username, password):
    stored_password = USERS.get(username)
    if stored_password is None:
        return False
    return password == stored_password


# ---- App UI ----
app_ui = ui.page_fluid(
    ui.output_ui("main_ui")
)


# ---- App Server ----
def app_server(input: Inputs, output: Outputs, session: Session):

    logged_in = reactive.Value(False)
    username_val = reactive.Value("")

    @output
    @render.ui
    def main_ui():
        if DEVMODE or logged_in.get():
            # Logged in — show full navbar with footer and logo
            return ui.page_navbar(
                ui.nav_panel("About", about_ui("about")),
                ui.nav_panel("Overview", overview_ui("overview")),
                ui.nav_panel("Pipe", pipe_ui("pipe")),
                ui.nav_panel("Validation", validation_ui("validation")),
                ui.nav_panel("Variables", variables_ui("variables")),
                ui.nav_panel("Classes", class_ui("class")),
                ui.nav_panel("Labels", labels_ui("labels")),
                ui.nav_panel("Diff", diff_ui("diff")),
                title=ui.a(
                    ui.span(ui.img(src="logo.png", height="60px", class_="me-2"), "Sp3ctr"),
                    href="/",
                    class_="text-decoration-none d-flex align-items-center text-body",
                ),
                footer=ui.tags.footer(
                    {"style": "text-align: center; padding: 10px; font-size: 0.9em; color: #666;"},
                    ui.HTML("Created with "),
                    ui.tags.a(
                        emoji.emojize(":top_hat:"),
                        href="https://gitlab.lrz.de/edgar-treischl/OddJob",
                        target="_blank",
                        style="color: #666; text-decoration: underline;",
                    ),
                    ui.HTML(", shiny, and "),
                    ui.tags.a(
                        emoji.emojize(":octopus:"),
                        href="https://gitlab.lrz.de/edgar-treischl/octopussy",
                        target="_blank",
                        style="color: #666; text-decoration: underline;",
                    ),
                    ui.HTML(" | By: "),
                    ui.tags.a(
                        "Edgar Treischl",
                        href="https://edgar-treischl.de",
                        target="_blank",
                        style="color: #666; text-decoration: underline;",
                    )
                )
            )
        else:
            # Not logged in — show login form (changed ui.panel_main to ui.div)
            return ui.div(
                ui.row(
                    ui.h2("Sp3ctr Identity Check"),
                    ui.div(style = "margin-bottom: 30px;"),
                    ui.column(
                        6,
                        ui.img(src="logo.png", alt="Spectre Logo", style="max-width: 100%; height: auto;")
                        ),
                        ui.column(
                            6,
                            ui.input_text("username", "Agent:"),
                            ui.input_password("password", "Secret:"),
                            ui.input_action_button("login_btn", "Log In"),
                            ui.output_text("login_message")
                            )
                            ),
                            style="max-width: 600px; margin: 50px auto;"  # centers the whole container
                        )


    @output
    @render.text
    def login_message():
        if input.login_btn() and not logged_in.get():
            return "Access denied. Your 00 status has not been granted."
        return ""


    @reactive.Effect
    @reactive.event(input.login_btn)
    def login():
        if DEVMODE:
            logged_in.set(True)
            username_val.set("developer")
        else:
            user = input.username()
            pwd = input.password()
            if validate_user(user, pwd):
                logged_in.set(True)
                username_val.set(user)
            else:
                logged_in.set(False)



    @reactive.Effect
    def load_modules():
        if DEVMODE or logged_in.get():
            about_server("about")
            overview_server("overview")
            pipe_server("pipe")
            validation_server("validation")
            variables_server("variables")
            class_server("class")
            labels_server("labels")
            diff_server("diff")







www_dir = Path(__file__).parent / "www"
app = App(app_ui, app_server, static_assets=www_dir)
