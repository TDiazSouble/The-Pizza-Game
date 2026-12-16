import tkinter as tk
from tkinter import messagebox
try:
    from ctypes import windll  # only on Windows
except ImportError:
    windll = None
import re, random, os, base64, binascii
from time import sleep


FONT = 'Felix Titling'
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(BASE_DIR, 'savedgame.txt')
ICON_FILE = os.path.join(BASE_DIR, 'Pizza.ico')
IMAGE_FILE = os.path.join(BASE_DIR, 'Pizza.png')
SAVE_HEADER = 'Mejores puntajes:\n----------------------------'
MAX_TRIES = 10
MAX_NAME_LENGTH = 15

######################################################## Texts

TEXTS = {
    'es': {
        'play': 'Jugar',
        'settings': 'Configuración',
        'settings_title': 'Configuración del juego',
        'language': 'Idioma: ',
        'start': 'Empezar',
        'highscores': 'Mejores puntajes',
        'howto': 'Cómo jugar',
        'exit': 'Salir',
        'back': 'Volver',
        'try': 'Probar',
        'name_placeholder': 'Nombre',
        'user_info': 'Usuario: {user}\nIntentos: {tries}',
        'game_info_start': 'El número que probaste:',
        'game_info': ('El número que probaste: {number}\n'
                      'Le pegaste a {almost} {numbers_word}\n'
                      'y {correct} {verb} en la posición correcta.\n'
                      'Números intentados: {tried}'),
        'number_singular': 'número',
        'number_plural': 'números',
        'verb_singular': 'está',
        'verb_plural': 'están',
        'error': 'Error',
        'only_4_digits': 'Solo se pueden ingresar 4 dígitos',
        'not_a_number': 'No ingresaste un número',
        'wrong_name': 'Ingresaste un nombre incorrecto',
        'warning': 'Alerta',
        'back_warning': 'Si salís vas a tener que empezar de nuevo. ¿Querés salir igual?',
        'exit_warning': '¿No vas a proteger tus datos del hacker? ¿Querés salir igual?',
        'win_title': 'Ganaste',
        'win_text': 'Te salvaste de un virus',
        'lose_title': 'Error perdiste',
        'lose_text': 'Te entró un virus',
        'highscores_title': 'Los mejores puntajes',
        'highscores_empty': 'Acá van a aparecer los mejores puntajes',
        'intro': ('Este juego es peligroso.\n'
                  'Vas a pelear mano a mano contra un hacker.\n'
                  'Tenés que adivinar la contraseña para proteger tus datos,\n'
                  'antes que el hacker logre entrar a tu computadora.\n'
                  '¿Estás dispuesto a correr el riesgo?'),
        'howto_text': ("-Objetivo:\n"
                       "Adivinar la contraseña de 4 dígitos, en la menor cantidad de intentos posibles.\n"
                       "A los 10 intentos el hacker se apodera de tu computadora y perdés.\n"
                       "Después de intentar con un número de 4 dígitos, van a salir ayudas:\n"
                       "\n"
                       "-Posiciones:\n"
                       "Te indica si le pegaste a algún número y la posición del número es correcta.\n"
                       "Por ejemplo: ponés '1782' y el número para ganar era '1082', entonces le\n"
                       "pegaste a 3 posiciones.\n"
                       "\n"
                       "-Números:\n"
                       "Te indica si le pegaste a algún número, aunque no esté en la posición correcta.\n"
                       "Por ejemplo: ponés '0231' y el número para ganar era '8012', entonces le pegaste\n"
                       "a 3 números."),
    },
    'en': {
        'play': 'Start',
        'settings': 'Settings',
        'settings_title': 'Game Settings',
        'language': 'Language select: ',
        'start': 'Start',
        'highscores': 'High scores',
        'howto': 'How to play',
        'exit': 'Exit',
        'back': 'Back',
        'try': 'Try',
        'name_placeholder': 'Name',
        'user_info': 'User: {user}\nTries: {tries}',
        'game_info_start': 'Try a 4-digit numeric password',
        'game_info': ('Last number tried: {number}\n'
                      'You guessed {almost} {numbers_word}\n'
                      'and {correct} {verb} in the correct position.\n'
                      'Numbers tried: {tried}'),
        'number_singular': 'number',
        'number_plural': 'numbers',
        'verb_singular': 'is',
        'verb_plural': 'are',
        'error': 'Error',
        'only_4_digits': 'Only 4 digits allowed',
        'not_a_number': 'That is not a number',
        'wrong_name': 'Incorrect name',
        'warning': 'Warning',
        'back_warning': 'Going back to the menu restarts the game, are you sure?',
        'exit_warning': 'Leave your data unprotected against the hacker? Exit anyway?',
        'win_title': 'Win',
        'win_text': 'You successfully protected your computer from the hacker',
        'lose_title': 'You lose',
        'lose_text': 'The hacker took over your computer',
        'highscores_title': 'High scores',
        'highscores_empty': 'High scores will be displayed on this screen',
        'intro': ('This is a dangerous game.\n'
                  'You have to fight a hacker.\n'
                  'To protect your data, you will need to guess the password,\n'
                  'before the hacker gets control of your computer.\n'
                  'Are you taking the risk?'),
        'howto_text': ("-Objective:\n"
                       "Guess the 4-digit numeric password before the hacker gets your computer.\n"
                       "After 10 tries, the hacker takes over your computer and you lose.\n"
                       "After trying a number, help will be displayed:\n"
                       "\n"
                       "-Numbers:\n"
                       "Tells you how many numbers from your input are in the password.\n"
                       "Example: You try '0231' and the password was '8012'\n"
                       "then you have guessed 3 numbers.\n"
                       "\n"
                       "-Positions:\n"
                       "Tells you how many numbers from your input are in the correct position.\n"
                       "Example: You try '1782' and the password was '1082'\n"
                       "then you guessed 3 positions."),
    },
}

LANGUAGES = ['en', 'es']  # index used by the language selector in settings

######################################################## Game logic

def encode(clear, key='4'):
    enc = []
    for i in range(len(clear)):
        key_c = key[i % len(key)]
        enc.append(chr((ord(clear[i]) + ord(key_c)) % 256))
    return base64.urlsafe_b64encode("".join(enc).encode()).decode()


def decode(enc, key='4'):
    dec = []
    enc = base64.urlsafe_b64decode(enc).decode()
    for i in range(len(enc)):
        key_c = key[i % len(key)]
        dec.append(chr((256 + ord(enc[i]) - ord(key_c)) % 256))
    return "".join(dec)


def new_password():
    """4 different random digits, as a list of strings."""
    digits = []
    number = random.randint(0, 9)
    digits.append(str(number))
    for i in range(3):
        while str(number) in digits:
            number = random.randint(0, 9)
        digits.append(str(number))
    return digits


def check_guess(password, guess):
    """Return (digits in the right position, digits in the password, win)."""
    correct = sum(1 for digit, right in zip(guess, password) if digit == right)
    # each password digit counts once, even if the guess repeats it ('1111' vs '1234' is 1, not 4)
    almost_correct = len(set(guess) & set(password))
    return correct, almost_correct, correct == 4


def parse_scores(text):
    """Best scores from the decoded save file, as (tries, user) sorted by tries.

    Players with the same number of tries keep the order in which they won.
    """
    scores = []
    for line in text.splitlines():
        match = re.fullmatch(r'User: (\S+) - (\d+)', line.strip())
        if match:
            scores.append((int(match.group(2)), match.group(1)))
    return sorted(scores, key=lambda score: score[0])

######################################################## Window

class PizzaGame(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("The Pizza Game")
        self.config(bg='black', cursor='crosshair')
        self.photo = tk.PhotoImage(file=IMAGE_FILE, master=self)
        if windll is not None:
            self.iconbitmap(ICON_FILE)
        else:
            self.iconphoto(True, self.photo)  # .ico files only work on Windows
        self.maximize()
        self.language = tk.IntVar(self, 0)
        self.frame = None
        self.intro_timer = None
        self.username = ''
        self.password = []
        self.tried_list = []
        self.saved_game()
        self.launcher()

    def maximize(self):
        try:
            self.state('zoomed')  # Windows and macOS
        except tk.TclError:
            try:
                self.attributes('-zoomed', True)  # Linux
            except tk.TclError:
                pass

    @property
    def t(self):
        return TEXTS[LANGUAGES[self.language.get()]]

    ################################### helpers ########

    def show(self, build):
        """Destroy the current screen and build a new one."""
        if self.frame is not None:
            self.frame.destroy()
        self.frame = tk.Frame(self, bg='black')
        build(self.frame)
        self.frame.pack()

    def button(self, parent, text, command, size=20, **kwargs):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bd=kwargs.pop('bd', 0),
            bg='black',
            fg='white',
            activeforeground='green',
            activebackground='black',
            font=(FONT, size),
            **kwargs
        )

    def title_label(self, parent):
        return tk.Label(
            parent,
            image=self.photo,
            text='The Pizza Game',
            compound='bottom',
            bg='black',
            fg='white',
            pady=30,
            font=(FONT, 30)
        )

    def back_and_exit(self, parent, row, back_command, exit_command=None, pady=120, columns=(0, 2)):
        self.button(parent, self.t['back'], back_command, size=15).grid(row=row, column=columns[0], pady=pady)
        self.button(parent, self.t['exit'], exit_command or self.quit, size=15).grid(row=row, column=columns[1], pady=pady)

    ################################### Launcher ########

    def launcher(self):
        def build(frame):
            self.title_label(frame).grid(row=0, column=0, pady=15)
            self.button(frame, self.t['play'], self.start_game).grid(row=1, column=0, pady=20)
            self.button(frame, self.t['settings'], self.settings).grid(row=2, column=0, pady=20)
            self.button(frame, self.t['exit'], self.quit, highlightcolor='green').grid(row=3, column=0, pady=20)
        self.show(build)

    def start_game(self):
        self.attributes('-fullscreen', True)
        self.intro()

    def settings(self):
        def build(frame):
            tk.Label(frame, text=self.t['settings_title'], bg='black', fg='white',
                     font=(FONT, 30)).pack(pady=40)
            options = tk.Frame(frame, bg='black')
            tk.Label(options, text=self.t['language'], bg='black', fg='white',
                     font=(FONT, 20)).pack(side=tk.LEFT, anchor='center', padx=20)
            for text, value in (('English', 0), ('Español', 1)):
                tk.Radiobutton(
                    options,
                    text=text,
                    variable=self.language,
                    value=value,
                    command=self.settings,  # redraw the screen in the chosen language
                    indicator=0,
                    bg='black',
                    fg='white',
                    highlightbackground='black',
                    selectcolor='green',
                    activebackground='grey',
                    activeforeground='white',
                    font=(FONT, 15)
                ).pack(side=tk.RIGHT, anchor='center', padx=5)
            options.pack(pady=80)
            self.button(frame, self.t['back'], self.launcher, size=15).pack(pady=80)
        self.show(build)

    ################################### Intro ########

    def intro(self):
        def build(frame):
            self.title_label(frame).grid(row=0, column=0, pady=15)
            canvas = tk.Canvas(frame, bg='black', highlightthickness=0)
            canvas.grid(row=1, column=0)
            canvas_text = canvas.create_text(0, 0, anchor=tk.NW, justify=tk.CENTER, fill='white')

            def update_canvas():
                box = canvas.bbox(canvas_text)
                if box:
                    canvas.configure(width=box[2] - box[0])

            intro_string = self.t['intro']
            delta = 80  # time delay between chars, in milliseconds
            delay = 0
            for char in range(len(intro_string) + 1):
                s = intro_string[:char]
                canvas.after(delay, lambda s=s: canvas.itemconfigure(canvas_text, font=(FONT, 20), text=s))
                canvas.after(delay, update_canvas)
                delay += delta

            self.button(frame, '>>>>', self.skip_intro, size=25).grid(row=3, column=0)
            wait = len(intro_string) * delta + 5600  # time to read after the whole text appears
            self.intro_timer = self.after(wait, self.skip_intro)
        self.show(build)

    def skip_intro(self):
        if self.intro_timer is not None:
            self.after_cancel(self.intro_timer)
            self.intro_timer = None
        self.menu()

    ################################### Menu ########

    def menu(self):
        def build(frame):
            self.title_label(frame).grid(row=0, column=0, pady=15)
            self.button(frame, self.t['start'], self.name).grid(row=1, column=0, pady=20)
            self.button(frame, self.t['highscores'], self.highscores).grid(row=2, column=0, pady=20)
            self.button(frame, self.t['howto'], self.howto).grid(row=3, column=0, pady=20)
            self.button(frame, self.t['exit'], self.quit, highlightcolor='green').grid(row=4, column=0, pady=20)
        self.show(build)

    ################################### Name ########

    def name(self):
        def build(frame):
            self.title_label(frame).grid(row=0, column=1, pady=15)
            validate = self.register(
                lambda text: text == '' or (text.isalpha() and len(text) <= MAX_NAME_LENGTH))
            self.name_entry = tk.Entry(
                frame,
                borderwidth=10,
                width=21,
                bg='black',
                fg='white',
                insertbackground='white',
                font=(FONT, 20),
                validate='key',
                validatecommand=(validate, '%P')
            )
            self.name_entry.grid(row=1, column=1, pady=20)
            self.name_entry.insert(0, self.t['name_placeholder'])
            self.name_entry.bind("<FocusIn>", self.clear_name_placeholder)
            self.name_entry.bind("<Return>", lambda evt: self.submit_name())
            self.button(frame, self.t['start'], self.submit_name, bd=2, width=20, pady=5).grid(row=2, column=1, pady=20)
            self.back_and_exit(frame, 4, self.menu, pady=80)
        self.show(build)

    def clear_name_placeholder(self, evt=None):
        if self.name_entry.get() == self.t['name_placeholder']:
            self.name_entry.delete(0, 'end')

    def submit_name(self):
        username = self.name_entry.get()
        if len(username) == 0 or username == self.t['name_placeholder']:
            messagebox.showinfo(self.t['error'], self.t['wrong_name'], master=self)
        else:
            self.username = username
            self.game()

    ################################### Game ########

    def restart(self):
        self.tried_list = []
        self.password = new_password()

    def game(self):
        self.restart()

        def build(frame):
            self.user_info = tk.Label(
                frame,
                text=self.t['user_info'].format(user=self.username, tries=0),
                bg='black',
                fg='white',
                bd=0,
                pady=5,
                font=(FONT, 20)
            )
            self.user_info.grid(row=1, column=1, pady=20)

            validate = self.register(lambda text: text == '' or (text.isdigit() and len(text) <= 4))
            self.game_entry = tk.Entry(
                frame,
                borderwidth=10,
                width=21,
                bg='black',
                fg='white',
                insertbackground='white',
                font=(FONT, 20),
                validate='key',
                validatecommand=(validate, '%P')
            )
            self.game_entry.grid(row=2, column=1, pady=20)
            self.game_entry.bind("<Return>", lambda evt: self.submit_guess())
            self.game_entry.focus_set()

            self.button(frame, self.t['try'], self.submit_guess, bd=2, width=20).grid(row=3, column=1, pady=20)

            self.game_info = tk.Label(
                frame,
                fg='white',
                bg='black',
                font=(FONT, 20),
                borderwidth=2,
                highlightcolor="white",
                relief="solid",
                text=self.t['game_info_start']
            )
            self.game_info.grid(row=4, column=1, pady=15)
            self.back_and_exit(frame, 5, self.back_from_game, self.exit_from_game)
        self.show(build)

    def submit_guess(self):  # most of the game
        number = self.game_entry.get()
        self.game_entry.delete(0, tk.END)
        self.game_entry.focus_set()
        if not number.isdigit():
            messagebox.showinfo(self.t['error'], self.t['not_a_number'], master=self)
            return
        if len(number) != 4:
            messagebox.showinfo(self.t['error'], self.t['only_4_digits'], master=self)
            return

        correct, almost_correct, win = check_guess(self.password, number)
        self.tried_list.append(number)
        self.user_info.configure(text=self.t['user_info'].format(user=self.username, tries=len(self.tried_list)))
        self.game_info.configure(text=self.t['game_info'].format(
            number=number,
            almost=almost_correct,
            numbers_word=self.t['number_singular'] if almost_correct == 1 else self.t['number_plural'],
            correct=correct,
            verb=self.t['verb_singular'] if correct == 1 else self.t['verb_plural'],
            tried=self.tried_list
        ))
        if win:
            self.winning()
        elif len(self.tried_list) >= MAX_TRIES:
            self.losing()

    def winning(self):
        self.write_score()
        messagebox.showinfo(self.t['win_title'], self.t['win_text'], master=self)
        self.menu()

    def losing(self):
        messagebox.showinfo(self.t['lose_title'], self.t['lose_text'], master=self)
        self.menu()
        if os.name == 'nt':  # the hacker hibernates the computer (Windows only)
            sleep(2)
            os.system("shutdown /h")

    def back_from_game(self):
        if messagebox.askokcancel(master=self, message=self.t['back_warning'], title=self.t['warning']):
            self.menu()

    def exit_from_game(self):
        if messagebox.askokcancel(master=self, message=self.t['exit_warning'], title=self.t['warning']):
            self.quit()

    ################################### Highscores ########

    def highscores(self):
        def build(frame):
            tk.Label(frame, bg='black', fg='white', text=self.t['highscores_title'],
                     font=(FONT, 30)).grid(row=0, column=1, pady=50)
            tk.Label(frame, bg='black', fg='white', text=self.scores_text(),
                     font=(FONT, 20)).grid(row=1, column=1, pady=60)
            self.back_and_exit(frame, 4, self.menu)
        self.show(build)

    def scores_text(self):
        scores = parse_scores(self.read_save())
        if len(scores) == 0:
            return self.t['highscores_empty']
        lines = ''
        for position, (tries, user) in enumerate(scores[:5], start=1):
            lines += f"{position}) {user} - {tries}\n"
        return lines

    ################################### How to play ########

    def howto(self):
        def build(frame):
            tk.Label(frame, bg='black', fg='white', font=(FONT, 30), pady=30,
                     text=self.t['howto']).grid(row=0, column=1, pady=15)
            canvas = tk.Canvas(frame, bg='black', width=1000, height=350, highlightthickness=0)
            canvas.grid(row=1, column=1, pady=50)
            canvas_text = canvas.create_text(0, 0, text='', anchor=tk.NW, fill='white')

            howto_string = self.t['howto_text']
            text_binary = ''
            for line in howto_string.splitlines():
                for i in line:
                    text_binary += i if i == ' ' else str(random.randint(0, 1))
                text_binary += '\n'

            delta = 13  # time delay between chars, in milliseconds
            delay = 0
            for char in range(len(howto_string) + 1):
                s = howto_string[:char] + text_binary[char:]
                canvas.after(delay, lambda s=s: canvas.itemconfigure(canvas_text, font=(FONT, 15), text=s))
                delay += delta

            self.back_and_exit(frame, 2, self.menu, pady=10, columns=(0, 3))
        self.show(build)

    ################################### Save file ########

    def read_save(self):
        """Decoded save file. A missing or broken file starts a new one."""
        try:
            with open(SAVE_FILE, encoding='utf-8') as f:
                return decode(f.read())
        except (OSError, ValueError, binascii.Error):
            self.write_save(SAVE_HEADER)
            return SAVE_HEADER

    def write_save(self, text):
        with open(SAVE_FILE, 'w', encoding='utf-8') as f:
            f.write(encode(text))

    def write_score(self):
        text = self.read_save() + f'\nUser: {self.username} - {len(self.tried_list)}'
        self.write_save(text)

    def saved_game(self):  # create the file to save scores
        if not os.path.exists(SAVE_FILE):
            self.write_save(SAVE_HEADER)

#### start ####

def main():
    if windll is not None:
        try:
            windll.shcore.SetProcessDpiAwareness(1)  # sharp text on high DPI screens
        except (AttributeError, OSError):
            pass  # older Windows versions
    game = PizzaGame()
    game.mainloop()


if __name__ == '__main__':
    main()
