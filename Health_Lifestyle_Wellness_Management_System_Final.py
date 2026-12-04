import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime, date

DB_NAME = "wellness.db"


# ============================================================
# DATABASE
# ============================================================

def connect_db():
    return sqlite3.connect(DB_NAME)


def initialize_database():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT,
            phone TEXT,
            weight REAL NOT NULL,
            height REAL NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS health_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            log_date TEXT UNIQUE NOT NULL,
            water REAL DEFAULT 0,
            steps INTEGER DEFAULT 0,
            sleep REAL DEFAULT 0,
            exercise INTEGER DEFAULT 0,
            mood TEXT DEFAULT 'Normal',
            bmi REAL,
            bmi_category TEXT,
            wellness_score INTEGER DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            dosage TEXT,
            medicine_time TEXT NOT NULL,
            frequency TEXT,
            stock INTEGER DEFAULT 0,
            low_stock_limit INTEGER DEFAULT 0,
            instructions TEXT,
            active INTEGER DEFAULT 1
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS dose_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            medicine_id INTEGER NOT NULL,
            medicine_name TEXT NOT NULL,
            scheduled_time TEXT NOT NULL,
            taken_time TEXT,
            status TEXT NOT NULL,
            date TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ============================================================
# HEALTH CALCULATIONS
# ============================================================

def calculate_bmi(weight, height):
    if height <= 0:
        return 0.0

    return weight / (height * height)


def bmi_category(bmi):

    if bmi < 18.5:
        return "Underweight"

    if bmi < 25:
        return "Normal weight"

    if bmi < 30:
        return "Overweight"

    return "Obesity"


def water_status(water):

    if water >= 2.5:
        return "Goal achieved"

    if water >= 2.0:
        return "Almost there"

    return "Drink more water"


def steps_status(steps):

    if steps >= 7000:
        return "Goal achieved"

    if steps >= 5000:
        return "Almost there"

    return "Walk more"


def sleep_status(sleep):

    if sleep < 7:
        return "Try to get more sleep"

    if sleep <= 9:
        return "Good sleep duration"

    return "Longer than recommended target"


def exercise_status(minutes):

    if minutes >= 30:
        return "Good exercise"

    if minutes >= 15:
        return "Good progress"

    return "Try to be more active"


# ============================================================
# WELLNESS SCORE
# ============================================================

def calculate_wellness_score(
    water,
    steps,
    sleep,
    exercise,
    mood
):

    score = 0

    # Water
    if water >= 2.5:
        score += 20

    elif water >= 2.0:
        score += 15

    elif water >= 1.5:
        score += 10


    # Steps
    if steps >= 7000:
        score += 20

    elif steps >= 5000:
        score += 15

    elif steps >= 3000:
        score += 10


    # Sleep
    if 7 <= sleep <= 9:
        score += 20

    elif 6 <= sleep < 7 or 9 < sleep <= 10:
        score += 12

    else:
        score += 5


    # Exercise
    if exercise >= 30:
        score += 20

    elif exercise >= 15:
        score += 12

    else:
        score += 5


    # Mood
    mood_points = {
        "Excellent": 20,
        "Good": 16,
        "Normal": 12,
        "Low": 7,
        "Very Low": 3
    }

    score += mood_points.get(mood, 10)

    return score


# ============================================================
# MAIN APPLICATION
# ============================================================

class HealthWellnessApp:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "Health & Lifestyle Wellness Management System"
        )

        self.root.geometry("1250x760")

        self.root.minsize(
            1050,
            650
        )

        self.reminder_windows = {}

        self.setup_style()

        self.build_layout()

        self.show_dashboard()

        self.check_reminders()


    # ========================================================
    # STYLE
    # ========================================================

    def setup_style(self):

        style = ttk.Style()

        try:
            style.theme_use("clam")

        except tk.TclError:
            pass

        style.configure(
            "Title.TLabel",
            font=("Arial", 22, "bold")
        )

        style.configure(
            "Heading.TLabel",
            font=("Arial", 16, "bold")
        )

        style.configure(
            "SubHeading.TLabel",
            font=("Arial", 12, "bold")
        )

        style.configure(
            "TButton",
            font=("Arial", 10),
            padding=7
        )

        style.configure(
            "Treeview",
            rowheight=28,
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            font=("Arial", 10, "bold")
        )


    # ========================================================
    # COMMON UI
    # ========================================================

    def clear_main(self):

        for widget in self.main.winfo_children():
            widget.destroy()


    def page_title(
        self,
        title,
        subtitle=""
    ):

        ttk.Label(
            self.main,
            text=title,
            style="Title.TLabel"
        ).pack(
            anchor="w",
            padx=25,
            pady=(20, 3)
        )

        if subtitle:

            ttk.Label(
                self.main,
                text=subtitle
            ).pack(
                anchor="w",
                padx=25,
                pady=(0, 15)
            )


    def make_card(
        self,
        parent,
        title,
        value,
        row,
        column
    ):

        card = ttk.LabelFrame(
            parent,
            text=title,
            padding=15
        )

        card.grid(
            row=row,
            column=column,
            padx=8,
            pady=8,
            sticky="nsew"
        )

        ttk.Label(
            card,
            text=value,
            font=("Arial", 16, "bold")
        ).pack()

        return card


    # ========================================================
    # MAIN MENU
    # ========================================================

    def build_layout(self):

        header = ttk.Frame(
            self.root,
            padding=10
        )

        header.pack(
            fill="x"
        )


        ttk.Label(
            header,
            text="HEALTH & LIFESTYLE WELLNESS MANAGEMENT SYSTEM",
            style="Title.TLabel"
        ).pack(
            side="left",
            padx=10,
            pady=5
        )


        ttk.Button(
            header,
            text="Exit",
            command=self.exit_app
        ).pack(
            side="right",
            padx=10
        )


        body = ttk.Frame(
            self.root
        )

        body.pack(
            fill="both",
            expand=True
        )


        self.sidebar = ttk.Frame(
            body,
            padding=10
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )


        self.main = ttk.Frame(
            body
        )

        self.main.pack(
            side="right",
            fill="both",
            expand=True
        )


        menu_items = [

            ("Dashboard", self.show_dashboard),

            ("Personal Details",
             self.show_personal_details),

            ("BMI Calculator",
             self.show_bmi),

            ("Water Tracker",
             self.show_water),

            ("Steps Tracker",
             self.show_steps),

            ("Sleep Tracker",
             self.show_sleep),

            ("Exercise Tracker",
             self.show_exercise),

            ("Daily Summary",
             self.show_daily_summary),

            ("Health Report",
             self.show_health_report),

            ("Mood & Wellness",
             self.show_wellness),

            ("Medicine Management",
             self.show_medicines),

            ("Medicine Reminder",
             self.show_medicine_reminder),

            ("Dose History",
             self.show_dose_history),

            ("Adherence",
             self.show_adherence),

            ("Low Stock",
             self.show_low_stock),

            ("Health History",
             self.show_health_history)

        ]


        for text, command in menu_items:

            ttk.Button(
                self.sidebar,
                text=text,
                command=command,
                width=24
            ).pack(
                fill="x",
                pady=3
            )


    # ========================================================
    # DASHBOARD
    # ========================================================

    def show_dashboard(self):

        self.clear_main()

        self.page_title(
            "Dashboard",
            "Complete overview of your health, lifestyle and medicines."
        )


        conn = connect_db()

        cur = conn.cursor()


        cur.execute("""
            SELECT name
            FROM users
            ORDER BY id DESC
            LIMIT 1
        """)

        user = cur.fetchone()


        today = date.today().isoformat()


        cur.execute("""
            SELECT
                water,
                steps,
                sleep,
                exercise,
                mood,
                bmi,
                bmi_category,
                wellness_score
            FROM health_logs
            WHERE log_date=?
        """, (today,))

        health = cur.fetchone()


        cur.execute("""
            SELECT COUNT(*)
            FROM medicines
            WHERE active=1
        """)

        medicine_count = cur.fetchone()[0]


        cur.execute("""
            SELECT COUNT(*)
            FROM medicines
            WHERE active=1
            AND stock <= low_stock_limit
        """)

        low_stock = cur.fetchone()[0]


        conn.close()


        grid = ttk.Frame(
            self.main
        )

        grid.pack(
            fill="x",
            padx=17
        )


        for i in range(3):

            grid.columnconfigure(
                i,
                weight=1
            )


        name = (
            user[0]
            if user
            else "Not set"
        )


        bmi_text = "Not recorded"
        score_text = "Not recorded"
        water_text = "Not recorded"
        steps_text = "Not recorded"
        exercise_text = "Not recorded"
        sleep_text = "Not recorded"


        if health:

            bmi_text = (
                f"{health[5]:.2f}"
                if health[5] is not None
                else "Not recorded"
            )

            score_text = f"{health[7]}/100"

            water_text = f"{health[0]:.1f} L"

            steps_text = str(
                health[1]
            )

            exercise_text = (
                f"{health[3]} min"
            )

            sleep_text = (
                f"{health[2]:.1f} hrs"
            )


        self.make_card(
            grid,
            "User",
            name,
            0,
            0
        )

        self.make_card(
            grid,
            "Today's BMI",
            bmi_text,
            0,
            1
        )

        self.make_card(
            grid,
            "Wellness Score",
            score_text,
            0,
            2
        )

        self.make_card(
            grid,
            "Water",
            water_text,
            1,
            0
        )

        self.make_card(
            grid,
            "Steps",
            steps_text,
            1,
            1
        )

        self.make_card(
            grid,
            "Exercise",
            exercise_text,
            1,
            2
        )

        self.make_card(
            grid,
            "Medicines",
            str(medicine_count),
            2,
            0
        )

        self.make_card(
            grid,
            "Low Stock",
            str(low_stock),
            2,
            1
        )

        self.make_card(
            grid,
            "Sleep",
            sleep_text,
            2,
            2
        )


        ttk.Separator(
            self.main
        ).pack(
            fill="x",
            padx=25,
            pady=20
        )


        info = ttk.LabelFrame(
            self.main,
            text="Quick Start",
            padding=15
        )

        info.pack(
            fill="x",
            padx=25
        )


        ttk.Label(
            info,
            text=(
                "Use Personal Details first. Then enter today's BMI, "
                "water, steps, sleep, exercise and mood. Add medicines "
                "to enable reminders, dose history and adherence tracking."
            ),
            wraplength=850,
            justify="left"
        ).pack(
            anchor="w"
        )


    # ========================================================
    # PERSONAL DETAILS
    # ========================================================

    def show_personal_details(self):

        self.clear_main()

        self.page_title(
            "Personal Details",
            "Save your basic information for the health tracker."
        )


        conn = connect_db()

        cur = conn.cursor()


        cur.execute("""
            SELECT
                name,
                age,
                gender,
                phone,
                weight,
                height
            FROM users
            ORDER BY id DESC
            LIMIT 1
        """)

        user = cur.fetchone()

        conn.close()


        frame = ttk.LabelFrame(
            self.main,
            text="Personal Information",
            padding=20
        )

        frame.pack(
            fill="x",
            padx=25,
            pady=10
        )


        fields = [

            (
                "Name",
                user[0]
                if user
                else ""
            ),

            (
                "Age",
                user[1]
                if user
                else ""
            ),

            (
                "Gender",
                user[2]
                if user
                else ""
            ),

            (
                "Phone",
                user[3]
                if user
                else ""
            ),

            (
                "Weight (kg)",
                user[4]
                if user
                else ""
            ),

            (
                "Height (m)",
                user[5]
                if user
                else ""
            )

        ]


        entries = {}


        for i, (label, value) in enumerate(fields):

            ttk.Label(
                frame,
                text=label
            ).grid(
                row=i,
                column=0,
                sticky="w",
                padx=10,
                pady=7
            )


            entry = ttk.Entry(
                frame,
                width=35
            )

            entry.insert(
                0,
                str(value)
            )

            entry.grid(
                row=i,
                column=1,
                padx=10,
                pady=7
            )

            entries[label] = entry


        def save():

            try:

                name = entries[
                    "Name"
                ].get().strip()

                age = int(
                    entries["Age"].get()
                )

                gender = entries[
                    "Gender"
                ].get().strip()

                phone = entries[
                    "Phone"
                ].get().strip()

                weight = float(
                    entries["Weight (kg)"].get()
                )

                height = float(
                    entries["Height (m)"].get()
                )


                if (
                    not name
                    or age <= 0
                    or weight <= 0
                    or height <= 0
                ):
                    raise ValueError


                conn = connect_db()

                cur = conn.cursor()


                cur.execute(
                    "DELETE FROM users"
                )


                cur.execute("""
                    INSERT INTO users
                    (
                        name,
                        age,
                        gender,
                        phone,
                        weight,
                        height
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    name,
                    age,
                    gender,
                    phone,
                    weight,
                    height
                ))


                conn.commit()

                conn.close()


                messagebox.showinfo(
                    "Saved",
                    "Personal details saved successfully."
                )


            except (
                ValueError,
                TypeError
            ):

                messagebox.showerror(
                    "Invalid Input",
                    "Please enter valid personal details."
                )


        ttk.Button(
            frame,
            text="Save Personal Details",
            command=save
        ).grid(
            row=6,
            column=0,
            columnspan=2,
            pady=15
        )


    # ========================================================
    # BMI CALCULATOR
    # ========================================================

    def show_bmi(self):

        self.clear_main()

        self.page_title(
            "BMI Calculator",
            "Uses weight in kg and height in meters."
        )


        frame = ttk.LabelFrame(
            self.main,
            text="BMI",
            padding=20
        )

        frame.pack(
            fill="x",
            padx=25,
            pady=10
        )


        ttk.Label(
            frame,
            text="Weight (kg):"
        ).grid(
            row=0,
            column=0,
            padx=10,
            pady=8,
            sticky="w"
        )


        weight_entry = ttk.Entry(
            frame
        )

        weight_entry.grid(
            row=0,
            column=1,
            padx=10,
            pady=8
        )


        ttk.Label(
            frame,
            text="Height (m):"
        ).grid(
            row=1,
            column=0,
            padx=10,
            pady=8,
            sticky="w"
        )


        height_entry = ttk.Entry(
            frame
        )

        height_entry.grid(
            row=1,
            column=1,
            padx=10,
            pady=8
        )


        result = ttk.Label(
            frame,
            text="BMI: --",
            style="Heading.TLabel"
        )

        result.grid(
            row=3,
            column=0,
            columnspan=2,
            pady=12
        )


        def calculate():

            try:

                weight = float(
                    weight_entry.get()
                )

                height = float(
                    height_entry.get()
                )


                if (
                    weight <= 0
                    or height <= 0
                ):
                    raise ValueError


                bmi = calculate_bmi(
                    weight,
                    height
                )

                category = bmi_category(
                    bmi
                )


                result.config(
                    text=(
                        f"BMI: {bmi:.2f}"
                        f"   |   {category}"
                    )
                )


            except (
                ValueError,
                TypeError
            ):

                messagebox.showerror(
                    "Invalid Input",
                    "Enter valid weight and height."
                )


        ttk.Button(
            frame,
            text="Calculate BMI",
            command=calculate
        ).grid(
            row=2,
            column=0,
            columnspan=2,
            pady=8
        )


        ttk.Label(
            frame,
            text=(
                "BMI categories: "
                "<18.5 Underweight | "
                "18.5–24.9 Normal | "
                "25–29.9 Overweight | "
                "30+ Obesity"
            ),
            wraplength=700
        ).grid(
            row=4,
            column=0,
            columnspan=2,
            pady=8
        )


    # ========================================================
    # GET TODAY'S HEALTH DATA
    # ========================================================

    def get_today_health(self):

        conn = connect_db()

        cur = conn.cursor()


        cur.execute("""
            SELECT
                water,
                steps,
                sleep,
                exercise,
                mood,
                bmi,
                bmi_category,
                wellness_score
            FROM health_logs
            WHERE log_date=?
        """, (
            date.today().isoformat(),
        ))


        row = cur.fetchone()

        conn.close()

        return row


    # ========================================================
    # SAVE HEALTH DATA
    # ========================================================

    def save_health_log(
        self,
        water,
        steps,
        sleep,
        exercise,
        mood
    ):

        conn = connect_db()

        cur = conn.cursor()


        cur.execute("""
            SELECT
                weight,
                height
            FROM users
            ORDER BY id DESC
            LIMIT 1
        """)

        user = cur.fetchone()


        bmi = None

        category = None


        if user:

            bmi = calculate_bmi(
                float(user[0]),
                float(user[1])
            )

            category = bmi_category(
                bmi
            )


        score = calculate_wellness_score(
            water,
            steps,
            sleep,
            exercise,
            mood
        )


        cur.execute("""
            INSERT INTO health_logs
            (
                log_date,
                water,
                steps,
                sleep,
                exercise,
                mood,
                bmi,
                bmi_category,
                wellness_score
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(log_date)
            DO UPDATE SET

                water=excluded.water,
                steps=excluded.steps,
                sleep=excluded.sleep,
                exercise=excluded.exercise,
                mood=excluded.mood,
                bmi=excluded.bmi,
                bmi_category=excluded.bmi_category,
                wellness_score=excluded.wellness_score
        """, (
            date.today().isoformat(),
            water,
            steps,
            sleep,
            exercise,
            mood,
            bmi,
            category,
            score
        ))


        conn.commit()

        conn.close()


    # ========================================================
    # HEALTH TRACKER FORM
    # ========================================================

    def show_health_tracker_form(
        self,
        title,
        field_label,
        field_default,
        field_type,
        status_function
    ):

        self.clear_main()


        self.page_title(
            title,
            "Enter today's value and save it to the SQLite database."
        )


        frame = ttk.LabelFrame(
            self.main,
            text=title,
            padding=20
        )

        frame.pack(
            fill="x",
            padx=25,
            pady=10
        )


        ttk.Label(
            frame,
            text=field_label
        ).grid(
            row=0,
            column=0,
            padx=10,
            pady=10,
            sticky="w"
        )


        entry = ttk.Entry(
            frame,
            width=25
        )

        entry.insert(
            0,
            str(field_default)
        )

        entry.grid(
            row=0,
            column=1,
            padx=10,
            pady=10
        )


        result = ttk.Label(
            frame,
            text="Status: --",
            style="SubHeading.TLabel"
        )

        result.grid(
            row=2,
            column=0,
            columnspan=2,
            pady=12
        )


        today = self.get_today_health()


        if today:

            defaults = {

                "water": today[0],

                "steps": today[1],

                "sleep": today[2],

                "exercise": today[3]

            }


            if field_type in defaults:

                entry.delete(
                    0,
                    tk.END
                )

                entry.insert(
                    0,
                    str(defaults[field_type])
                )


        def save():

            try:

                if field_type in (
                    "water",
                    "sleep"
                ):

                    value = float(
                        entry.get()
                    )

                else:

                    value = int(
                        entry.get()
                    )


                if value < 0:

                    raise ValueError


                old = self.get_today_health()


                water = (
                    old[0]
                    if old
                    else 0
                )

                steps = (
                    old[1]
                    if old
                    else 0
                )

                sleep = (
                    old[2]
                    if old
                    else 0
                )

                exercise = (
                    old[3]
                    if old
                    else 0
                )

                mood = (
                    old[4]
                    if old
                    else "Normal"
                )


                if field_type == "water":

                    water = value

                elif field_type == "steps":

                    steps = value

                elif field_type == "sleep":

                    sleep = value

                elif field_type == "exercise":

                    exercise = value


                self.save_health_log(
                    water,
                    steps,
                    sleep,
                    exercise,
                    mood
                )


                result.config(
                    text=(
                        f"Status: "
                        f"{status_function(value)}"
                    )
                )


                messagebox.showinfo(
                    "Saved",
                    "Today's health data has been saved."
                )


            except (
                ValueError,
                TypeError
            ):

                messagebox.showerror(
                    "Invalid Input",
                    "Please enter a valid number."
                )


        ttk.Button(
            frame,
            text="Save",
            command=save
        ).grid(
            row=1,
            column=0,
            columnspan=2,
            pady=8
        )


    # ========================================================
    # WATER
    # ========================================================

    def show_water(self):

        self.show_health_tracker_form(
            "Water Tracker",
            "Water Intake (litres):",
            0,
            "water",
            water_status
        )


    # ========================================================
    # STEPS
    # ========================================================

    def show_steps(self):

        self.show_health_tracker_form(
            "Steps Tracker",
            "Steps Walked:",
            0,
            "steps",
            steps_status
        )


    # ========================================================
    # SLEEP
    # ========================================================

    def show_sleep(self):

        self.show_health_tracker_form(
            "Sleep Tracker",
            "Sleep (hours):",
            0,
            "sleep",
            sleep_status
        )


    # ========================================================
    # EXERCISE
    # ========================================================

    def show_exercise(self):

        self.show_health_tracker_form(
            "Exercise Tracker",
            "Exercise (minutes):",
            0,
            "exercise",
            exercise_status
        )


    # ========================================================
    # DAILY SUMMARY
    # ========================================================

    def show_daily_summary(self):

        self.clear_main()


        self.page_title(
            "Daily Summary",
            "Your complete health and lifestyle summary for today."
        )


        row = self.get_today_health()


        if not row:

            ttk.Label(
                self.main,
                text=(
                    "No health data recorded "
                    "for today yet."
                ),
                style="Heading.TLabel"
            ).pack(
                pady=40
            )

            return


        (
            water,
            steps,
            sleep,
            exercise,
            mood,
            bmi,
            category,
            score
        ) = row


        bmi_text = (
            f"{bmi:.2f}"
            if bmi is not None
            else "Not recorded"
        )


        category_text = (
            category
            if category
            else "Not recorded"
        )


        text = (

            "==========================================\n"

            "             DAILY SUMMARY\n"

            "==========================================\n\n"

            f"BMI             : {bmi_text}\n"

            f"BMI Category    : {category_text}\n"

            f"Water           : {water:.1f} L\n"

            f"Water Status    : {water_status(water)}\n"

            f"Steps           : {steps}\n"

            f"Steps Status    : {steps_status(steps)}\n"

            f"Sleep           : {sleep:.1f} hours\n"

            f"Sleep Status    : {sleep_status(sleep)}\n"

            f"Exercise        : {exercise} minutes\n"

            f"Exercise Status : {exercise_status(exercise)}\n"

            f"Mood            : {mood}\n"

            f"Wellness Score  : {score}/100\n"

            "=========================================="

        )


        box = tk.Text(
            self.main,
            height=22,
            width=85,
            font=("Courier New", 11)
        )


        box.pack(
            padx=25,
            pady=20,
            fill="both",
            expand=True
        )


        box.insert(
            "1.0",
            text
        )


        box.config(
            state="disabled"
        )


    # ========================================================
    # HEALTH REPORT
    # ========================================================

    def show_health_report(self):

        self.clear_main()


        self.page_title(
            "Health Report",
            "Detailed report combining the health tracker features."
        )


        row = self.get_today_health()


        conn = connect_db()

        cur = conn.cursor()


        cur.execute("""
            SELECT
                name,
                age,
                gender,
                phone,
                weight,
                height
            FROM users
            ORDER BY id DESC
            LIMIT 1
        """)

        user = cur.fetchone()

        conn.close()


        box = tk.Text(
            self.main,
            font=("Courier New", 11)
        )


        box.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )


        report = (

            "==========================================\n"

            "          HEALTH & LIFESTYLE REPORT\n"

            "==========================================\n\n"

            "PERSONAL DETAILS\n"

            "------------------------------------------\n"

        )


        if user:

            report += (

                f"Name       : {user[0]}\n"

                f"Age        : {user[1]}\n"

                f"Gender     : {user[2]}\n"

                f"Phone      : {user[3]}\n"

                f"Weight     : {user[4]} kg\n"

                f"Height     : {user[5]} m\n"

            )

        else:

            report += (
                "Personal details not saved.\n"
            )


        report += (

            "\nHEALTH DETAILS\n"

            "------------------------------------------\n"

        )


        if row:

            bmi_text = (

                f"{row[5]:.2f}"

                if row[5] is not None

                else "Not recorded"

            )


            category_text = (
                row[6]
                if row[6]
                else "Not recorded"
            )


            report += (

                f"BMI        : {bmi_text}\n"

                f"Category   : {category_text}\n"

                f"Water      : {row[0]:.1f} L - "
                f"{water_status(row[0])}\n"

                f"Steps      : {row[1]} - "
                f"{steps_status(row[1])}\n"

                f"Sleep      : {row[2]:.1f} hours - "
                f"{sleep_status(row[2])}\n"

                f"Exercise   : {row[3]} minutes - "
                f"{exercise_status(row[3])}\n"

                f"Mood       : {row[4]}\n"

                f"Wellness   : {row[7]}/100\n"

            )

        else:

            report += (
                "Today's health data not saved.\n"
            )


        report += (

            "\n==========================================\n"

            "This report is for personal tracking and\n"

            "is not a medical diagnosis.\n"

            "=========================================="

        )


        box.insert(
            "1.0",
            report
        )


        box.config(
            state="disabled"
        )


    # ========================================================
    # MOOD & WELLNESS
    # ========================================================

    def show_wellness(self):

        self.clear_main()


        self.page_title(
            "Mood & Wellness",
            "Record mood and calculate a combined wellness score."
        )


        frame = ttk.LabelFrame(
            self.main,
            text="Today's Mood",
            padding=20
        )


        frame.pack(
            fill="x",
            padx=25,
            pady=15
        )


        ttk.Label(
            frame,
            text="Mood:"
        ).grid(
            row=0,
            column=0,
            padx=10,
            pady=10
        )


        mood_var = tk.StringVar(
            value="Normal"
        )


        mood_box = ttk.Combobox(
            frame,
            textvariable=mood_var,
            values=[
                "Excellent",
                "Good",
                "Normal",
                "Low",
                "Very Low"
            ],
            state="readonly",
            width=25
        )


        mood_box.grid(
            row=0,
            column=1,
            padx=10,
            pady=10
        )


        score_label = ttk.Label(
            frame,
            text="Wellness Score: --",
            style="Heading.TLabel"
        )


        score_label.grid(
            row=2,
            column=0,
            columnspan=2,
            pady=15
        )


        def save():

            old = self.get_today_health()


            water = (
                old[0]
                if old
                else 0
            )

            steps = (
                old[1]
                if old
                else 0
            )

            sleep = (
                old[2]
                if old
                else 0
            )

            exercise = (
                old[3]
                if old
                else 0
            )


            mood = mood_var.get()


            self.save_health_log(
                water,
                steps,
                sleep,
                exercise,
                mood
            )


            updated = self.get_today_health()


            score_label.config(
                text=(
                    f"Wellness Score: "
                    f"{updated[7]}/100"
                )
            )


            messagebox.showinfo(
                "Saved",
                "Mood and wellness score saved."
            )


        ttk.Button(
            frame,
            text="Save Mood",
            command=save
        ).grid(
            row=1,
            column=0,
            columnspan=2,
            pady=8
        )


        current = self.get_today_health()


        if current:

            mood_var.set(
                current[4]
            )

            score_label.config(
                text=(
                    f"Wellness Score: "
                    f"{current[7]}/100"
                )
            )


        ttk.Label(
            self.main,
            text=(
                "The score combines water, steps, sleep, "
                "exercise and mood. It is a simple project "
                "metric, not a medical score."
            ),
            wraplength=850
        ).pack(
            anchor="w",
            padx=30,
            pady=10
        )


    # ========================================================
    # MEDICINE COLUMNS
    # ========================================================

    def medicine_columns(self):

        return (

            "id",
            "name",
            "dosage",
            "time",
            "frequency",
            "stock",
            "limit",
            "instructions",
            "active"

        )


    # ========================================================
    # REFRESH MEDICINE TABLE
    # ========================================================

    def refresh_medicine_tree(
        self,
        tree
    ):

        for item in tree.get_children():

            tree.delete(
                item
            )


        conn = connect_db()

        cur = conn.cursor()


        cur.execute("""
            SELECT
                id,
                name,
                dosage,
                medicine_time,
                frequency,
                stock,
                low_stock_limit,
                instructions,
                active
            FROM medicines
            ORDER BY medicine_time
        """)


        rows = cur.fetchall()

        conn.close()


        for row in rows:

            active = (
                "Yes"
                if row[8]
                else "No"
            )


            tree.insert(
                "",
                "end",
                values=row[:8] + (
                    active,
                )
            )


    # ========================================================
    # MEDICINE MANAGEMENT
    # ========================================================

    def show_medicines(self):

        self.clear_main()


        self.page_title(
            "Medicine Management",
            "Add, view and manage medicines stored in SQLite."
        )


        form = ttk.LabelFrame(
            self.main,
            text="Add Medicine",
            padding=15
        )


        form.pack(
            fill="x",
            padx=25,
            pady=8
        )


        labels = [

            ("Medicine Name", 0),

            ("Dosage", 1),

            ("Time (HH:MM)", 2),

            ("Frequency", 3),

            ("Stock", 4),

            ("Low Stock Limit", 5),

            ("Instructions", 6)

        ]


        entries = {}


        for label, row in labels:

            ttk.Label(
                form,
                text=label
            ).grid(
                row=row,
                column=0,
                padx=8,
                pady=5,
                sticky="w"
            )


            entry = ttk.Entry(
                form,
                width=35
            )


            entry.grid(
                row=row,
                column=1,
                padx=8,
                pady=5
            )


            entries[label] = entry


        entries[
            "Time (HH:MM)"
        ].insert(
            0,
            "08:00"
        )


        entries[
            "Frequency"
        ].insert(
            0,
            "Daily"
        )


        entries[
            "Stock"
        ].insert(
            0,
            "10"
        )


        entries[
            "Low Stock Limit"
        ].insert(
            0,
            "3"
        )


        tree = ttk.Treeview(
            self.main,
            columns=self.medicine_columns(),
            show="headings",
            height=11
        )


        headings = {

            "id": "ID",

            "name": "Name",

            "dosage": "Dosage",

            "time": "Time",

            "frequency": "Frequency",

            "stock": "Stock",

            "limit": "Low Limit",

            "instructions": "Instructions",

            "active": "Active"

        }


        widths = {

            "id": 45,

            "name": 120,

            "dosage": 80,

            "time": 65,

            "frequency": 90,

            "stock": 60,

            "limit": 70,

            "instructions": 180,

            "active": 60

        }


        for col in self.medicine_columns():

            tree.heading(
                col,
                text=headings[col]
            )

            tree.column(
                col,
                width=widths[col]
            )


        tree.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )


        def add():

            try:

                name = entries[
                    "Medicine Name"
                ].get().strip()


                dosage = entries[
                    "Dosage"
                ].get().strip()


                med_time = entries[
                    "Time (HH:MM)"
                ].get().strip()


                frequency = entries[
                    "Frequency"
                ].get().strip()


                stock = int(
                    entries[
                        "Stock"
                    ].get()
                )


                limit = int(
                    entries[
                        "Low Stock Limit"
                    ].get()
                )


                instructions = entries[
                    "Instructions"
                ].get().strip()


                datetime.strptime(
                    med_time,
                    "%H:%M"
                )


                if (
                    not name
                    or stock < 0
                    or limit < 0
                ):

                    raise ValueError


                conn = connect_db()

                cur = conn.cursor()


                cur.execute("""
                    INSERT INTO medicines
                    (
                        name,
                        dosage,
                        medicine_time,
                        frequency,
                        stock,
                        low_stock_limit,
                        instructions,
                        active
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, 1)
                """, (
                    name,
                    dosage,
                    med_time,
                    frequency,
                    stock,
                    limit,
                    instructions
                ))


                conn.commit()

                conn.close()


                self.refresh_medicine_tree(
                    tree
                )


                for entry in entries.values():

                    entry.delete(
                        0,
                        tk.END
                    )


                entries[
                    "Time (HH:MM)"
                ].insert(
                    0,
                    "08:00"
                )


                entries[
                    "Frequency"
                ].insert(
                    0,
                    "Daily"
                )


                entries[
                    "Stock"
                ].insert(
                    0,
                    "10"
                )


                entries[
                    "Low Stock Limit"
                ].insert(
                    0,
                    "3"
                )


                messagebox.showinfo(
                    "Saved",
                    "Medicine added successfully."
                )


            except (
                ValueError,
                TypeError
            ):

                messagebox.showerror(
                    "Invalid Medicine",
                    "Check the medicine details. "
                    "Time must be HH:MM."
                )


        def deactivate_selected():

            selected = tree.selection()


            if not selected:

                messagebox.showwarning(
                    "Select Medicine",
                    "Select a medicine first."
                )

                return


            med_id = tree.item(
                selected[0]
            )["values"][0]


            if not messagebox.askyesno(
                "Confirm",
                "Deactivate this medicine?"
            ):

                return


            conn = connect_db()

            cur = conn.cursor()


            cur.execute(
                """
                UPDATE medicines
                SET active=0
                WHERE id=?
                """,
                (med_id,)
            )


            conn.commit()

            conn.close()


            self.refresh_medicine_tree(
                tree
            )


        ttk.Button(
            form,
            text="Add Medicine",
            command=add
        ).grid(
            row=7,
            column=0,
            padx=8,
            pady=8
        )


        ttk.Button(
            form,
            text="Deactivate Selected",
            command=deactivate_selected
        ).grid(
            row=7,
            column=1,
            padx=8,
            pady=8,
            sticky="w"
        )


        self.refresh_medicine_tree(
            tree
        )


    # ========================================================
    # MEDICINE REMINDER
    # ========================================================

    def get_medicines_due_now(self):

        current_time = datetime.now().strftime(
            "%H:%M"
        )

        today = date.today().isoformat()


        conn = connect_db()

        cur = conn.cursor()


        cur.execute("""
            SELECT
                id,
                name,
                dosage,
                medicine_time,
                frequency,
                stock,
                low_stock_limit,
                instructions
            FROM medicines
            WHERE active=1
            AND medicine_time=?
        """, (
            current_time,
        ))


        rows = cur.fetchall()

        result = []


        for row in rows:

            cur.execute("""
                SELECT COUNT(*)
                FROM dose_logs
                WHERE medicine_id=?
                AND scheduled_time=?
                AND date=?
            """, (
                row[0],
                row[3],
                today
            ))


            if cur.fetchone()[0] == 0:

                result.append(
                    row
                )


        conn.close()

        return result


    def check_reminders(self):

        try:

            due = self.get_medicines_due_now()


            for medicine in due:

                med_id = medicine[0]


                if (
                    med_id
                    not in self.reminder_windows
                ):

                    self.show_reminder_popup(
                        medicine
                    )


        except sqlite3.Error:

            pass


        self.root.after(
            30000,
            self.check_reminders
        )


    # ========================================================
    # MEDICINE REMINDER PAGE
    # ========================================================

    def show_medicine_reminder(self):

        self.clear_main()


        self.page_title(
            "Medicine Reminder",
            "The application checks active medicines every 30 seconds."
        )


        ttk.Label(
            self.main,
            text=(
                "Reminder time is based on your "
                "computer's local clock."
            ),
            style="SubHeading.TLabel"
        ).pack(
            anchor="w",
            padx=25,
            pady=10
        )


        frame = ttk.LabelFrame(
            self.main,
            text="Active Medicines",
            padding=15
        )


        frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )


        tree = ttk.Treeview(
            frame,
            columns=(
                "name",
                "dosage",
                "time",
                "frequency",
                "stock"
            ),
            show="headings"
        )


        for col, heading, width in [

            (
                "name",
                "Medicine",
                180
            ),

            (
                "dosage",
                "Dosage",
                120
            ),

            (
                "time",
                "Time",
                90
            ),

            (
                "frequency",
                "Frequency",
                110
            ),

            (
                "stock",
                "Stock",
                80
            )

        ]:

            tree.heading(
                col,
                text=heading
            )

            tree.column(
                col,
                width=width
            )


        tree.pack(
            fill="both",
            expand=True
        )


        conn = connect_db()

        cur = conn.cursor()


        cur.execute("""
            SELECT
                name,
                dosage,
                medicine_time,
                frequency,
                stock
            FROM medicines
            WHERE active=1
            ORDER BY medicine_time
        """)


        rows = cur.fetchall()

        conn.close()


        for row in rows:

            tree.insert(
                "",
                "end",
                values=row
            )


        ttk.Label(
            self.main,
            text=(
                "Use Medicine Management to add "
                "or change medicine times."
            )
        ).pack(
            padx=25,
            pady=10
        )


    # ========================================================
    # REMINDER POPUP
    # ========================================================

    def show_reminder_popup(
        self,
        medicine
    ):

        (
            med_id,
            name,
            dosage,
            med_time,
            frequency,
            stock,
            low_limit,
            instructions
        ) = medicine


        if med_id in self.reminder_windows:

            return


        popup = tk.Toplevel(
            self.root
        )


        popup.title(
            "Medicine Reminder"
        )


        popup.geometry(
            "450x320"
        )


        popup.transient(
            self.root
        )


        self.reminder_windows[
            med_id
        ] = popup


        ttk.Label(
            popup,
            text="MEDICINE REMINDER",
            style="Title.TLabel"
        ).pack(
            pady=(20, 10)
        )


        details = (

            f"{name}\n"

            f"{dosage}\n"

            f"Scheduled: {med_time}\n"

            f"Frequency: {frequency}\n"

            f"{instructions}"

        )


        ttk.Label(
            popup,
            text=details,
            justify="center",
            font=("Arial", 12),
            wraplength=380
        ).pack(
            pady=10
        )


        buttons = ttk.Frame(
            popup
        )

        buttons.pack(
            pady=15
        )


        def close_popup():

            self.reminder_windows.pop(
                med_id,
                None
            )


            if popup.winfo_exists():

                popup.destroy()


        def record_dose(
            status
        ):

            today = date.today().isoformat()

            taken_time = None


            if status == "Taken":

                taken_time = (
                    datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
                )


            conn = connect_db()

            cur = conn.cursor()


            cur.execute("""
                INSERT INTO dose_logs
                (
                    medicine_id,
                    medicine_name,
                    scheduled_time,
                    taken_time,
                    status,
                    date
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                med_id,
                name,
                med_time,
                taken_time,
                status,
                today
            ))


            if status == "Taken":

                cur.execute("""
                    UPDATE medicines
                    SET stock =
                        CASE
                            WHEN stock > 0
                            THEN stock - 1
                            ELSE 0
                        END
                    WHERE id=?
                """, (
                    med_id,
                ))


            conn.commit()

            conn.close()


        def taken():

            record_dose(
                "Taken"
            )

            close_popup()


            messagebox.showinfo(
                "Dose Recorded",
                f"{name} marked as TAKEN."
            )


        def missed():

            record_dose(
                "Missed"
            )

            close_popup()


            messagebox.showwarning(
                "Dose Recorded",
                f"{name} marked as MISSED."
            )


        def snooze():

            close_popup()


            messagebox.showinfo(
                "Snoozed",
                (
                    f"{name} reminder will appear "
                    f"again in 10 minutes."
                )
            )


            def show_again():

                conn = connect_db()

                cur = conn.cursor()


                today = date.today().isoformat()


                cur.execute("""
                    SELECT COUNT(*)
                    FROM dose_logs
                    WHERE medicine_id=?
                    AND scheduled_time=?
                    AND date=?
                """, (
                    med_id,
                    med_time,
                    today
                ))


                already_recorded = (
                    cur.fetchone()[0]
                )


                conn.close()


                if already_recorded == 0:

                    self.show_reminder_popup(
                        medicine
                    )


            self.root.after(
                10 * 60 * 1000,
                show_again
            )


        ttk.Button(
            buttons,
            text="PILL TAKEN",
            command=taken
        ).grid(
            row=0,
            column=0,
            padx=5
        )


        ttk.Button(
            buttons,
            text="SNOOZE 10 MIN",
            command=snooze
        ).grid(
            row=0,
            column=1,
            padx=5
        )


        ttk.Button(
            buttons,
            text="MISSED",
            command=missed
        ).grid(
            row=0,
            column=2,
            padx=5
        )


    # ========================================================
    # DOSE HISTORY
    # ========================================================

    def show_dose_history(self):

        self.clear_main()


        self.page_title(
            "Dose History",
            "Taken and missed medicine doses."
        )


        tree = ttk.Treeview(
            self.main,
            columns=(
                "medicine",
                "scheduled",
                "taken",
                "status",
                "date"
            ),
            show="headings"
        )


        for col, heading, width in [

            (
                "medicine",
                "Medicine",
                180
            ),

            (
                "scheduled",
                "Scheduled",
                100
            ),

            (
                "taken",
                "Taken Time",
                180
            ),

            (
                "status",
                "Status",
                100
            ),

            (
                "date",
                "Date",
                100
            )

        ]:

            tree.heading(
                col,
                text=heading
            )

            tree.column(
                col,
                width=width
            )


        tree.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )


        conn = connect_db()

        cur = conn.cursor()


        cur.execute("""
            SELECT
                medicine_name,
                scheduled_time,
                COALESCE(
                    taken_time,
                    '-'
                ),
                status,
                date
            FROM dose_logs
            ORDER BY id DESC
        """)


        rows = cur.fetchall()

        conn.close()


        for row in rows:

            tree.insert(
                "",
                "end",
                values=row
            )


        if not rows:

            ttk.Label(
                self.main,
                text="No dose history available yet."
            ).pack(
                pady=5
            )


    # ========================================================
    # ADHERENCE
    # ========================================================

    def show_adherence(self):

        self.clear_main()


        self.page_title(
            "Medicine Adherence",
            "Percentage of logged doses that were taken."
        )


        conn = connect_db()

        cur = conn.cursor()


        cur.execute("""
            SELECT
                medicine_id,
                medicine_name,
                COUNT(*) AS total,
                SUM(
                    CASE
                        WHEN status='Taken'
                        THEN 1
                        ELSE 0
                    END
                ) AS taken
            FROM dose_logs
            GROUP BY medicine_id, medicine_name
            ORDER BY medicine_name
        """)


        rows = cur.fetchall()

        conn.close()


        tree = ttk.Treeview(
            self.main,
            columns=(
                "medicine",
                "total",
                "taken",
                "missed",
                "adherence"
            ),
            show="headings"
        )


        for col, heading in [

            (
                "medicine",
                "Medicine"
            ),

            (
                "total",
                "Logged Doses"
            ),

            (
                "taken",
                "Taken"
            ),

            (
                "missed",
                "Missed"
            ),

            (
                "adherence",
                "Adherence %"
            )

        ]:

            tree.heading(
                col,
                text=heading
            )


        tree.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )


        for (
            _,
            name,
            total,
            taken
        ) in rows:

            taken = taken or 0

            missed = (
                total - taken
            )


            percentage = (

                taken / total * 100

                if total

                else 0

            )


            tree.insert(
                "",
                "end",
                values=(
                    name,
                    total,
                    taken,
                    missed,
                    f"{percentage:.1f}%"
                )
            )


        if not rows:

            ttk.Label(
                self.main,
                text=(
                    "No dose records yet. "
                    "Adherence will appear after "
                    "reminders are answered."
                )
            ).pack(
                pady=5
            )


    # ========================================================
    # LOW STOCK
    # ========================================================

    def show_low_stock(self):

        self.clear_main()


        self.page_title(
            "Low Stock",
            "Medicines at or below their low-stock limit."
        )


        tree = ttk.Treeview(
            self.main,
            columns=(
                "name",
                "stock",
                "limit",
                "status"
            ),
            show="headings"
        )


        for col, heading in [

            (
                "name",
                "Medicine"
            ),

            (
                "stock",
                "Current Stock"
            ),

            (
                "limit",
                "Low Limit"
            ),

            (
                "status",
                "Status"
            )

        ]:

            tree.heading(
                col,
                text=heading
            )


        tree.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )


        conn = connect_db()

        cur = conn.cursor()


        cur.execute("""
            SELECT
                name,
                stock,
                low_stock_limit
            FROM medicines
            WHERE active=1
            AND stock <= low_stock_limit
            ORDER BY stock
        """)


        rows = cur.fetchall()

        conn.close()


        for (
            name,
            stock,
            limit
        ) in rows:

            tree.insert(
                "",
                "end",
                values=(
                    name,
                    stock,
                    limit,
                    "LOW STOCK"
                )
            )


        if not rows:

            ttk.Label(
                self.main,
                text=(
                    "No medicines are currently "
                    "low in stock."
                )
            ).pack(
                pady=5
            )


    # ========================================================
    # HEALTH HISTORY
    # ========================================================

    def show_health_history(self):

        self.clear_main()


        self.page_title(
            "Health History",
            "Saved daily health and lifestyle records."
        )


        tree = ttk.Treeview(
            self.main,
            columns=(
                "date",
                "water",
                "steps",
                "sleep",
                "exercise",
                "mood",
                "bmi",
                "score"
            ),
            show="headings"
        )


        headings = [

            (
                "date",
                "Date"
            ),

            (
                "water",
                "Water (L)"
            ),

            (
                "steps",
                "Steps"
            ),

            (
                "sleep",
                "Sleep"
            ),

            (
                "exercise",
                "Exercise"
            ),

            (
                "mood",
                "Mood"
            ),

            (
                "bmi",
                "BMI"
            ),

            (
                "score",
                "Score"
            )

        ]


        for col, heading in headings:

            tree.heading(
                col,
                text=heading
            )


        tree.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )


        conn = connect_db()

        cur = conn.cursor()


        cur.execute("""
            SELECT
                log_date,
                water,
                steps,
                sleep,
                exercise,
                mood,
                bmi,
                wellness_score
            FROM health_logs
            ORDER BY log_date DESC
        """)


        rows = cur.fetchall()

        conn.close()


        for row in rows:

            bmi = (

                f"{row[6]:.2f}"

                if row[6] is not None

                else "-"

            )


            tree.insert(
                "",
                "end",
                values=(
                    row[0],
                    row[1],
                    row[2],
                    row[3],
                    row[4],
                    row[5],
                    bmi,
                    row[7]
                )
            )


        if not rows:

            ttk.Label(
                self.main,
                text=(
                    "No health history has "
                    "been saved yet."
                )
            ).pack(
                pady=5
            )


    # ========================================================
    # EXIT
    # ========================================================

    def exit_app(self):

        if messagebox.askyesno(
            "Exit",
            "Do you want to exit the application?"
        ):

            self.root.destroy()


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    initialize_database()

    root = tk.Tk()

    app = HealthWellnessApp(
        root
    )

    root.mainloop()