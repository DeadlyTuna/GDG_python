import tkinter as tk
from tkinter import messagebox
import turtle

class LSystemArchitect:
    def __init__(self, root):
        self.root = root
        self.root.title("L-System Fractal Architect")
        self.root.geometry("1000x800")

        # Configuration variables
        self.axiom_var = tk.StringVar(value="X")
        # Default rules for a Dragon Curve or similar, user can change
        # Example: Dragon Curve: X -> X+YF+, Y -> -FX-Y
        # Plant: X -> F+[[X]-X]-F[-FX]+X, F -> FF (Barnsley fern-ish)
        # Let's start with a simple tree: F -> FF-[-F+F+F]+[+F-F-F] requires F axiom
        # Or the classic "Common Plant": X->F+[[X]-X]-F[-FX]+X, F->FF 
        self.rules_text = tk.StringVar(value="X=F+[[X]-X]-F[-FX]+X\nF=FF") 
        self.angle_var = tk.DoubleVar(value=25.0)
        self.iterations_var = tk.IntVar(value=4)
        self.length_var = tk.DoubleVar(value=10.0)

        self._setup_ui()

    def _setup_ui(self):
        # --- Left Panel: Controls ---
        control_panel = tk.Frame(self.root, width=300, bg="#f0f0f0", padx=10, pady=10)
        control_panel.pack(side=tk.LEFT, fill=tk.Y)
        control_panel.pack_propagate(False) # Prevent shrinking

        # Header
        tk.Label(control_panel, text="Settings", font=("Helvetica", 16, "bold"), bg="#f0f0f0").pack(pady=(0, 20))

        # Axiom
        tk.Label(control_panel, text="Axiom:", bg="#f0f0f0", anchor="w").pack(fill=tk.X)
        tk.Entry(control_panel, textvariable=self.axiom_var).pack(fill=tk.X, pady=(0, 10))

        # Rules
        tk.Label(control_panel, text="Rules (Symbol=Replacement):", bg="#f0f0f0", anchor="w").pack(fill=tk.X)
        self.txt_rules = tk.Text(control_panel, height=8, width=30)
        self.txt_rules.insert(tk.END, "X=F+[[X]-X]-F[-FX]+X\nF=FF")
        self.txt_rules.pack(fill=tk.X, pady=(0, 10))
        tk.Label(control_panel, text="One rule per line.", bg="#f0f0f0", font=("Arial", 8), fg="gray").pack(fill=tk.X)


        # Angle
        tk.Label(control_panel, text="Angle (degrees):", bg="#f0f0f0", anchor="w").pack(fill=tk.X)
        tk.Entry(control_panel, textvariable=self.angle_var).pack(fill=tk.X, pady=(0, 10))

        # Iterations
        tk.Label(control_panel, text="Iterations:", bg="#f0f0f0", anchor="w").pack(fill=tk.X)
        tk.Spinbox(control_panel, from_=0, to=10, textvariable=self.iterations_var).pack(fill=tk.X, pady=(0, 10))

        # Step Length
        tk.Label(control_panel, text="Step Length:", bg="#f0f0f0", anchor="w").pack(fill=tk.X)
        tk.Entry(control_panel, textvariable=self.length_var).pack(fill=tk.X, pady=(0, 20))

        # Generate Button
        self.btn_generate = tk.Button(control_panel, text="Generate Fractal", command=self.on_generate, 
                                      bg="#4CAF50", fg="white", font=("Helvetica", 12, "bold"), height=2)
        self.btn_generate.pack(fill=tk.X)
        
        # Info Label
        self.lbl_status = tk.Label(control_panel, text="Ready", bg="#f0f0f0", fg="blue", wraplength=280)
        self.lbl_status.pack(pady=20)


        # --- Right Panel: Turtle Canvas ---
        canvas_frame = tk.Frame(self.root, bg="white")
        canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(canvas_frame, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Initialize Turtle
        self.screen = turtle.TurtleScreen(self.canvas)
        self.screen.bgcolor("white")
        self.t = turtle.RawTurtle(self.screen)
        self.t.hideturtle()
        self.t.speed(0) # Max speed, but we will use tracer(0, 0) anyway

    @staticmethod
    def derive_l_system(axiom, rules, iterations):
        """
        Derive the L-System string after N iterations using parallel replacement.
        """
        current_string = axiom
        for _ in range(iterations):
            next_string = []
            for char in current_string:
                # Parallel replacement: check if char is in rules, else keep char
                next_string.append(rules.get(char, char))
            current_string = "".join(next_string)
        return current_string

    def get_color(self, depth):
        # List of colors for depth levels
        colors = ["#228B22", "#32CD32", "#6B8E23", "#808000", "#556B2F", "#006400"]
        return colors[depth % len(colors)]

    def on_generate(self):
        """Handle Generate button: parse rules, derive L-system, and draw."""
        try:
            self.lbl_status.config(text="Generating...")
            self.btn_generate.config(state=tk.DISABLED)

            axiom = self.axiom_var.get().strip()
            # Read rules from the Text widget
            raw_rules = self.txt_rules.get("1.0", tk.END).strip().splitlines()
            rules = {}
            for line in raw_rules:
                if not line.strip():
                    continue
                if '=' not in line:
                    messagebox.showerror("Rules Error", f"Invalid rule: {line}")
                    return
                left, right = line.split('=', 1)
                rules[left.strip()] = right.strip()

            angle = float(self.angle_var.get())
            iterations = int(self.iterations_var.get())
            length = float(self.length_var.get())

            instruction_string = self.derive_l_system(axiom, rules, iterations)
            self.draw_l_system(instruction_string, angle, length, iterations)
            self.lbl_status.config(text="Done")

        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            self.btn_generate.config(state=tk.NORMAL)
    def draw_l_system(self, instruction_string, angle, length, total_iterations):
        # Optimization: Turn off animations
        self.screen.tracer(0, 0)
        
        self.t.reset()
        self.t.hideturtle()
        self.t.up()
        # Start at the bottom center to allow upward growth
        self.t.goto(0, -350) 
        self.t.setheading(90) # Point up
        self.t.down()
        
        # Stack for branches [x, y, heading, width, color_index/depth]
        stack = []
        depth = 0
        
        self.t.width(2)
        self.t.pencolor(self.get_color(depth))

        for char in instruction_string:
            if char == 'F':
                self.t.forward(length)
            elif char == '+':
                self.t.right(angle)
            elif char == '-':
                self.t.left(angle)
            elif char == '[':
                # Push state
                stack.append((self.t.pos(), self.t.heading(), self.t.width(), depth))
                depth += 1
                self.t.pencolor(self.get_color(depth))
                # Optional: Make branches thinner?
                # self.t.width(max(1, self.t.width() - 1))
            elif char == ']':
                # Pop state
                if stack:
                    pos, heading, width, saved_depth = stack.pop()
                    self.t.up()
                    self.t.goto(pos)
                    self.t.setheading(heading)
                    self.t.width(width) # Restore width
                    depth = saved_depth # Restore depth
                    self.t.pencolor(self.get_color(depth))
                    self.t.down()
        
        # Final update
        self.screen.update()

if __name__ == "__main__":
    root = tk.Tk()
    app = LSystemArchitect(root)
    root.mainloop()
