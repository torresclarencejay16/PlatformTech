from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.graphics import Color, Rectangle, RoundedRectangle


Window.size = (900, 700)
Window.minimum_width = 700
Window.minimum_height = 500


class CardBox(BoxLayout):
    def __init__(self, background_color=(0.12, 0.07, 0.19, 1), **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            self.card_color = Color(*background_color)
            self.card_rect = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[12],
            )
        self.bind(pos=self.update_card, size=self.update_card)

    def update_card(self, *args):
        self.card_rect.pos = self.pos
        self.card_rect.size = self.size


def parse_reference_string(text):
    text = text.replace(",", " ").strip()
    if not text:
        return []
    return [int(value) for value in text.split()]


def fifo(reference_string, frame_count):
    frames = []
    queue = []
    trace = []
    hits = 0
    faults = 0

    for index, page in enumerate(reference_string):
        replaced = "-"
        if page in frames:
            hits += 1
            result = "HIT"
        else:
            faults += 1
            result = "FAULT"
            if len(frames) < frame_count:
                frames.append(page)
                queue.append(page)
            else:
                replaced = queue.pop(0)
                position = frames.index(replaced)
                frames[position] = page
                queue.append(page)

        trace.append({
            "step": index + 1,
            "page": page,
            "frames": frames.copy(),
            "result": result,
            "replaced": replaced,
        })

    return trace, hits, faults


def lru(reference_string, frame_count):
    frames = []
    recent = []
    trace = []
    hits = 0
    faults = 0

    for index, page in enumerate(reference_string):
        replaced = "-"
        if page in frames:
            hits += 1
            result = "HIT"
            recent.remove(page)
            recent.append(page)
        else:
            faults += 1
            result = "FAULT"
            if len(frames) < frame_count:
                frames.append(page)
            else:
                replaced = recent.pop(0)
                position = frames.index(replaced)
                frames[position] = page
            recent.append(page)

        trace.append({
            "step": index + 1,
            "page": page,
            "frames": frames.copy(),
            "result": result,
            "replaced": replaced,
        })

    return trace, hits, faults


def optimal(reference_string, frame_count):
    frames = []
    trace = []
    hits = 0
    faults = 0

    for index, page in enumerate(reference_string):
        replaced = "-"
        if page in frames:
            hits += 1
            result = "HIT"
        else:
            faults += 1
            result = "FAULT"
            if len(frames) < frame_count:
                frames.append(page)
            else:
                future_positions = {}
                for frame_page in frames:
                    try:
                        future_positions[frame_page] = reference_string.index(
                            frame_page, index + 1
                        )
                    except ValueError:
                        future_positions[frame_page] = float("inf")

                replaced = max(
                    frames,
                    key=lambda frame_page: future_positions[frame_page],
                )
                position = frames.index(replaced)
                frames[position] = page

        trace.append({
            "step": index + 1,
            "page": page,
            "frames": frames.copy(),
            "result": result,
            "replaced": replaced,
        })

    return trace, hits, faults


class PageReplacementApp(App):
    def build(self):
        self.title = "Page Replacement Simulator"
        self.algorithm = "FIFO"
        Window.clearcolor = (0.055, 0.035, 0.095, 1)

        root = BoxLayout(
            orientation="vertical",
            padding=24,
            spacing=14,
        )

        title = Label(
            text="[b]Page Replacement Simulator[/b]",
            markup=True,
            font_size="30sp",
            size_hint_y=None,
            height=48,
            color=(0.97, 0.94, 1, 1),
        )
        root.add_widget(title)

        subtitle = Label(
            text="FIFO  •  LRU  •  Optimal",
            font_size="13sp",
            size_hint_y=None,
            height=24,
            color=(0.72, 0.60, 0.82, 1),
        )
        root.add_widget(subtitle)

        input_card = CardBox(
            orientation="vertical",
            size_hint_y=None,
            height=188,
            spacing=10,
            padding=16,
            background_color=(0.11, 0.07, 0.18, 1),
        )

        reference_row = BoxLayout(
            size_hint_y=None,
            height=44,
            spacing=8,
        )
        reference_row.add_widget(Label(
            text="[b]Reference String[/b]",
            markup=True,
            size_hint_x=None,
            width=170,
            halign="left",
            valign="middle",
        ))
        self.reference_input = TextInput(
            text="7 0 1 2 0 3 0 4 2 3",
            multiline=False,
            hint_text="Enter pages separated by spaces or commas",
            size_hint_x=1,
            font_size="16sp",
            background_normal="",
            background_color=(0.055, 0.035, 0.095, 1),
            foreground_color=(0.96, 0.97, 1, 1),
            cursor_color=(0.62, 0.38, 0.95, 1),
            padding=[12, 12, 12, 12],
        )
        reference_row.add_widget(self.reference_input)
        input_card.add_widget(reference_row)

        frame_row = BoxLayout(
            size_hint_y=None,
            height=44,
            spacing=8,
        )
        frame_row.add_widget(Label(
            text="[b]Page Frames[/b]",
            markup=True,
            size_hint_x=None,
            width=170,
            halign="left",
            valign="middle",
        ))
        self.frame_input = TextInput(
            text="3",
            multiline=False,
            input_filter="int",
            size_hint_x=1,
            font_size="16sp",
            background_normal="",
            background_color=(0.055, 0.035, 0.095, 1),
            foreground_color=(0.96, 0.97, 1, 1),
            cursor_color=(0.62, 0.38, 0.95, 1),
            padding=[12, 12, 12, 12],
        )
        frame_row.add_widget(self.frame_input)
        input_card.add_widget(frame_row)

        algorithm_row = BoxLayout(
            size_hint_y=None,
            height=48,
            spacing=10,
        )
        for name in ("FIFO", "LRU", "Optimal", "Compare All"):
            button = Button(
                text=name,
                background_normal="",
                background_color=(0.52, 0.28, 0.78, 1)
                if name != "Compare All"
                else (0.38, 0.20, 0.68, 1),
                font_size="14sp",
                bold=True,
            )
            button.bind(on_release=self.select_action)
            algorithm_row.add_widget(button)
        input_card.add_widget(algorithm_row)
        root.add_widget(input_card)

        summary_card = CardBox(
            orientation="vertical",
            size_hint_y=None,
            height=42,
            padding=[14, 8, 14, 8],
            background_color=(0.16, 0.08, 0.24, 1),
        )
        self.summary_label = Label(
            text="Choose an algorithm to start",
            halign="center",
            valign="middle",
            color=(0.88, 0.78, 1, 1),
        )
        self.summary_label.bind(
            size=lambda instance, size: setattr(instance, "text_size", size)
        )
        summary_card.add_widget(self.summary_label)
        root.add_widget(summary_card)

        self.table_scroll = ScrollView(
            size_hint=(1, 1),
            bar_width=10,
            do_scroll_x=True,
            do_scroll_y=True,
            scroll_type=["bars", "content"],
        )
        self.table_card = CardBox(
            orientation="vertical",
            size_hint=(None, None),
            width=Window.width - 64,
            height=102,
            spacing=8,
            padding=8,
            background_color=(0.095, 0.055, 0.15, 1),
        )
        self.table_heading = Label(
            text="[b]Frame-by-frame trace[/b]",
            markup=True,
            size_hint_y=None,
            height=30,
            halign="left",
            valign="middle",
        )
        self.table_card.add_widget(self.table_heading)
        self.table = GridLayout(
            cols=7,
            size_hint=(None, None),
            width=672,
            height=48,
            row_default_height=48,
            row_force_default=True,
            col_default_width=96,
            col_force_default=True,
            spacing=2,
        )
        self.table.bind(minimum_height=self.table.setter("height"))
        self.table_card.add_widget(self.table)
        self.table.bind(height=self.update_table_dimensions)
        self.table_scroll.bind(size=self.update_table_dimensions)
        self.table_scroll.add_widget(self.table_card)
        root.add_widget(self.table_scroll)

        self.show_empty_table()
        return root

    def select_action(self, button):
        if button.text == "Compare All":
            self.run_comparison()
        else:
            self.algorithm = button.text
            self.run_algorithm()

    def show_empty_table(self):
        self.table.clear_widgets()
        self.table_heading.text = "[b]Frame-by-frame trace[/b]"
        self.table.cols = 7
        headers = (
            "Step",
            "Page",
            "Frame 1",
            "Frame 2",
            "Frame 3",
            "Result",
            "Replaced",
        )
        for header in headers:
            self.table.add_widget(self.make_label(header, bold=True))

        self.update_table_dimensions()

    def update_table_dimensions(self, *args):
        column_width = self.table.col_default_width
        required_width = (
            column_width * self.table.cols
            + 2 * max(self.table.cols - 1, 0)
        )
        viewport_width = max(self.table_scroll.width, Window.width - 48)
        self.table.width = max(required_width, viewport_width - 16)
        self.table_card.width = self.table.width + 16
        self.table_card.height = self.table.height + 54

    def make_label(self, text, bold=False, width_hint=None, status=None):
        label = Label(
            text=f"[b]{text}[/b]" if bold else str(text),
            markup=True,
            size_hint_x=width_hint,
            halign="center",
            valign="middle",
            color=(1, 1, 1, 1) if status is None
            else (0.55, 1, 0.68, 1) if status == "HIT"
            else (1, 0.62, 0.62, 1),
            padding=(8, 8),
        )
        with label.canvas.before:
            if bold:
                cell_color = Color(0.34, 0.18, 0.55, 1)
            elif status == "HIT":
                cell_color = Color(0.08, 0.27, 0.22, 1)
            elif status == "FAULT":
                cell_color = Color(0.30, 0.16, 0.18, 1)
            else:
                cell_color = Color(0.11, 0.14, 0.21, 1)
            cell_rect = Rectangle(pos=label.pos, size=label.size)
        label.bind(pos=lambda *_: setattr(cell_rect, "pos", label.pos))
        label.bind(size=lambda *_: setattr(cell_rect, "size", label.size))
        label.bind(
            size=lambda instance, size: setattr(instance, "text_size", size)
        )
        return label

    def run_algorithm(self):
        try:
            reference_string = parse_reference_string(self.reference_input.text)
            frame_count = int(self.frame_input.text)
        except ValueError:
            self.summary_label.text = "Enter a valid reference string and frame count."
            self.show_empty_table()
            return

        if not reference_string:
            self.summary_label.text = "Enter at least one page reference."
            self.show_empty_table()
            return
        if frame_count <= 0:
            self.summary_label.text = "Number of frames must be greater than zero."
            self.show_empty_table()
            return

        if self.algorithm == "FIFO":
            trace, hits, faults = fifo(reference_string, frame_count)
        elif self.algorithm == "LRU":
            trace, hits, faults = lru(reference_string, frame_count)
        else:
            trace, hits, faults = optimal(reference_string, frame_count)

        self.display_trace(self.algorithm, trace, hits, faults)

    def run_comparison(self):
        try:
            reference_string = parse_reference_string(self.reference_input.text)
            frame_count = int(self.frame_input.text)
        except ValueError:
            self.summary_label.text = "Enter a valid reference string and frame count."
            self.show_empty_table()
            return

        if not reference_string or frame_count <= 0:
            self.summary_label.text = (
                "Enter at least one page and a frame count greater than zero."
            )
            self.show_empty_table()
            return

        algorithms = (
            ("FIFO", fifo(reference_string, frame_count)),
            ("LRU", lru(reference_string, frame_count)),
            ("Optimal", optimal(reference_string, frame_count)),
        )
        self.display_comparison(algorithms)

    def display_comparison(self, algorithms):
        self.table.clear_widgets()
        self.table_heading.text = "[b]Algorithm comparison[/b]"
        self.table.cols = 5
        headers = ("Algorithm", "Hits", "Faults", "Hit Rate", "Fault Rate")
        for header in headers:
            self.table.add_widget(self.make_label(header, bold=True))

        for name, (_, hits, faults) in algorithms:
            total = hits + faults
            hit_rate = (hits / total * 100) if total else 0
            fault_rate = (faults / total * 100) if total else 0
            values = (
                name,
                str(hits),
                str(faults),
                f"{hit_rate:.1f}%",
                f"{fault_rate:.1f}%",
            )
            for value in values:
                self.table.add_widget(
                    self.make_label(value)
                )

        self.update_table_dimensions()
        self.table_scroll.scroll_x = 0
        self.table_scroll.scroll_y = 1
        best = min(algorithms, key=lambda item: item[1][2])
        self.summary_label.text = (
            f"Comparison complete  |  Fewest faults: {best[0]} "
            f"({best[1][2]} faults)"
        )

    def display_trace(self, title, trace, hits, faults):
        frame_count = int(self.frame_input.text)
        self.table.clear_widgets()
        self.table_heading.text = f"[b]{title} frame-by-frame trace[/b]"
        self.table.cols = frame_count + 4
        headers = (
            ("Step", "Page")
            + tuple(f"Frame {number}" for number in range(1, frame_count + 1))
            + ("Result", "Replaced")
        )
        for header in headers:
            self.table.add_widget(self.make_label(header, bold=True))

        for row in trace:
            frame_slots = row["frames"] + ["-"] * (
                frame_count - len(row["frames"])
            )
            values = (
                row["step"],
                row["page"],
                *frame_slots,
                row["result"],
                row["replaced"],
            )
            for value in values:
                status = row["result"] if value == row["result"] else None
                self.table.add_widget(
                    self.make_label(value, status=status)
                )

        self.update_table_dimensions()
        self.table_scroll.scroll_x = 0
        self.table_scroll.scroll_y = 1
        total = hits + faults
        hit_rate = (hits / total * 100) if total else 0
        fault_rate = (faults / total * 100) if total else 0
        self.summary_label.text = (
            f"{title}  |  Hits: {hits}  |  Faults: {faults}  |  "
            f"Hit rate: {hit_rate:.1f}%  |  Fault rate: {fault_rate:.1f}%"
        )


if __name__ == "__main__":
    PageReplacementApp().run()