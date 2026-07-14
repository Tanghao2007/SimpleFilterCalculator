import tkinter as tk
from tkinter import ttk
import math

class RCFilterCalculator(tk.Tk):
    def __init__(self):
        super().__init__()

        # ---------------- 窗口基础设置 ----------------
        self.window_width = 680
        self.window_height = 460
        self.title("滤波电路计算器")
        self.geometry(f"{self.window_width}x{self.window_height}")
        self.configure(bg="#e5e7eb") 
        
        self.overrideredirect(True) 
        self.center_window(self.window_width, self.window_height)
        self.bind("<Map>", self.on_map)

        # ---------------- 变量定义 ----------------
        self.var_f = tk.StringVar()
        
        # 使用通用参数变量，以适应不同滤波器的需求 (R, C, L)
        self.var_p1 = tk.StringVar()
        self.var_p2 = tk.StringVar()
        
        self.lbl_p1_text = tk.StringVar(value="电阻 R (Ω):")
        self.lbl_p2_text = tk.StringVar(value="电容 C (F):")

        self.var_fc = tk.StringVar()
        self.var_A = tk.StringVar()
        
        self.var_type = tk.StringVar(value="RC低通滤波")

        # 绑定输入变化事件，实现自动计算
        self.var_f.trace_add("write", self.calculate)
        self.var_p1.trace_add("write", self.calculate)
        self.var_p2.trace_add("write", self.calculate)

        # ---------------- 构建UI界面 ----------------
        self.setup_custom_titlebar()
        self.setup_main_body()
        
        # 初始化界面状态
        self.on_filter_type_change()

    def center_window(self, width, height):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = int((screen_width - width) / 2)
        y = int((screen_height - height) / 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    # ================= UI 布局与构建 =================

    def setup_custom_titlebar(self):
        self.title_bar = tk.Frame(self, bg="#d1d5db", relief="flat", bd=0, height=35)
        self.title_bar.pack(side=tk.TOP, fill=tk.X)
        self.title_bar.pack_propagate(False)

        self.title_bar.bind("<ButtonPress-1>", self.start_move)
        self.title_bar.bind("<ButtonRelease-1>", self.stop_move)
        self.title_bar.bind("<B1-Motion>", self.do_move)

        lbl_version = tk.Label(self.title_bar, text="v1.2", font=("Arial", 9, "bold"), 
                               bg="#d1d5db", fg="#6b7280")
        lbl_version.pack(side=tk.LEFT, padx=10)

        btn_frame = tk.Frame(self.title_bar, bg="#d1d5db")
        btn_frame.pack(side=tk.RIGHT, padx=5)

        btn_min = tk.Button(btn_frame, text="一", font=("Microsoft YaHei", 10, "bold"), 
                            bg="#d1d5db", fg="#4b5563", bd=0, activebackground="#9ca3af", 
                            activeforeground="#000000", command=self.minimize_window, width=3)
        btn_min.pack(side=tk.LEFT, pady=2)

        btn_close = tk.Button(btn_frame, text="✕", font=("Microsoft YaHei", 10, "bold"), 
                              bg="#d1d5db", fg="#4b5563", bd=0, activebackground="#ef4444", 
                              activeforeground="white", command=self.destroy, width=3)
        btn_close.pack(side=tk.LEFT, pady=2)

        self.title_label = tk.Label(self.title_bar, text="综合滤波电路计算器", font=("Microsoft YaHei", 11, "bold"), 
                                    bg="#d1d5db", fg="#1f2937")
        self.title_label.place(relx=0.5, rely=0.5, anchor="center")
        self.title_label.bind("<ButtonPress-1>", self.start_move)
        self.title_label.bind("<B1-Motion>", self.do_move)

    def setup_main_body(self):
        self.bg_canvas = tk.Canvas(self, bg="#e5e7eb", highlightthickness=0)
        self.bg_canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.draw_bg_circuit_pattern()

        self.bg_canvas.columnconfigure(0, weight=13)
        self.bg_canvas.columnconfigure(1, weight=8)
        self.bg_canvas.rowconfigure(0, weight=5)
        self.bg_canvas.rowconfigure(1, weight=3)

        font_label = ("Microsoft YaHei", 10)
        font_entry = ("Arial", 11)

        # ---------- 左侧：输入输出参数 ----------
        left_frame = tk.Frame(self.bg_canvas, bg="white", highlightbackground="#d1d5db", highlightthickness=1)
        left_frame.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(20, 10), pady=20)
        
        tk.Label(left_frame, text="参数输入", font=("Microsoft YaHei", 12, "bold"), bg="white", fg="#1f2937").pack(pady=(15, 10))

        def create_dynamic_input_row(parent, textvariable_label, var):
            frame = tk.Frame(parent, bg="white")
            frame.pack(fill=tk.X, padx=25, pady=6)
            tk.Label(frame, textvariable=textvariable_label, font=font_label, bg="white", width=12, anchor="w", fg="#374151").pack(side=tk.LEFT)
            tk.Entry(frame, textvariable=var, font=font_entry, relief="solid", bd=1, bg="#ffffff").pack(side=tk.LEFT, fill=tk.X, expand=True)

        # 固定频率输入
        frame_f = tk.Frame(left_frame, bg="white")
        frame_f.pack(fill=tk.X, padx=25, pady=6)
        tk.Label(frame_f, text="频率 f (Hz):", font=font_label, bg="white", width=12, anchor="w", fg="#374151").pack(side=tk.LEFT)
        tk.Entry(frame_f, textvariable=self.var_f, font=font_entry, relief="solid", bd=1, bg="#ffffff").pack(side=tk.LEFT, fill=tk.X, expand=True)

        # 动态参数1、2输入
        create_dynamic_input_row(left_frame, self.lbl_p1_text, self.var_p1)
        create_dynamic_input_row(left_frame, self.lbl_p2_text, self.var_p2)

        ttk.Separator(left_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, padx=25, pady=20)
        tk.Label(left_frame, text="计算结果", font=("Microsoft YaHei", 12, "bold"), bg="white", fg="#1f2937").pack(pady=(5, 10))

        def create_output_row(parent, label_text, var):
            frame = tk.Frame(parent, bg="white")
            frame.pack(fill=tk.X, padx=25, pady=6)
            tk.Label(frame, text=label_text, font=font_label, bg="white", width=12, anchor="w", fg="#374151").pack(side=tk.LEFT)
            tk.Entry(frame, textvariable=var, font=font_entry, state="readonly", relief="solid", bd=1, readonlybackground="#f9fafb").pack(side=tk.LEFT, fill=tk.X, expand=True)

        create_output_row(left_frame, "截止频率 fc (Hz):", self.var_fc)
        create_output_row(left_frame, "增益 A:", self.var_A)

        # ---------- 右上侧：选择框与文字介绍 ----------
        right_top_frame = tk.Frame(self.bg_canvas, bg="white", highlightbackground="#d1d5db", highlightthickness=1)
        right_top_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 20), pady=(20, 10))
        right_top_frame.pack_propagate(False)

        tk.Label(right_top_frame, text="滤波形式", font=("Microsoft YaHei", 12, "bold"), bg="white", fg="#1f2937").pack(pady=(15, 10))
        
        style = ttk.Style()
        style.configure('TCombobox', arrowsize=15)
        
        # 扩展滤波可选项
        filter_options = ["RC低通滤波", "RC高通滤波", "LR低通滤波", "LR高通滤波", "LC低通滤波"]
        self.cmb_type = ttk.Combobox(right_top_frame, textvariable=self.var_type, values=filter_options, state="readonly", font=font_label, width=18)
        self.cmb_type.pack(pady=5)
        self.cmb_type.bind("<<ComboboxSelected>>", self.on_filter_type_change)

        self.lbl_desc = tk.Label(right_top_frame, text="", font=font_label, bg="white", fg="#6b7280")
        self.lbl_desc.pack(pady=15)

        # ---------- 右下侧：电路简图 ----------
        right_bottom_frame = tk.Frame(self.bg_canvas, bg="white", highlightbackground="#d1d5db", highlightthickness=1)
        right_bottom_frame.grid(row=1, column=1, sticky="nsew", padx=(10, 20), pady=(10, 20))

        tk.Label(right_bottom_frame, text="电路简图", font=("Microsoft YaHei", 12, "bold"), bg="white", fg="#1f2937").pack(pady=(10, 0))
        
        self.circuit_canvas = tk.Canvas(right_bottom_frame, bg="white", highlightthickness=0, width=250, height=130)
        self.circuit_canvas.pack(pady=5)

    def draw_bg_circuit_pattern(self):
        w, h = self.window_width, self.window_height - 35
        traces = [
            [(0, 50), (60, 50), (90, 80), (90, 160)],
            [(w, 60), (w-50, 60), (w-80, 90), (w-80, 180), (w-120, 220)],
            [(200, 0), (200, 30), (170, 60), (120, 60)],
            [(450, 0), (450, 40), (480, 70), (550, 70)],
            [(0, h-90), (50, h-90), (80, h-120), (80, h-200)],
            [(w, h-70), (w-60, h-70), (w-90, h-100), (w-90, h-220)],
            [(280, h), (280, h-40), (310, h-70), (400, h-70)],
            [(160, 230), (160, 280), (130, 310), (0, 310)],
            [(w-170, 280), (w-170, 330), (w-140, 360), (w, 360)]
        ]
        
        line_color = "#d1d5db" 
        node_color = "#9ca3af"
        via_fill = "#e5e7eb"
        
        for trace in traces:
            self.bg_canvas.create_line(trace, fill=line_color, width=2, joinstyle=tk.ROUND)
            lx, ly = trace[-1]
            self.bg_canvas.create_oval(lx-4, ly-4, lx+4, ly+4, fill=via_fill, outline=node_color, width=2)
            sx, sy = trace[0]
            if sx not in (0, w) and sy not in (0, h):
                 self.bg_canvas.create_oval(sx-4, sy-4, sx+4, sy+4, fill=via_fill, outline=node_color, width=2)

    # ================= 业务逻辑与计算 =================

    def on_filter_type_change(self, event=None):
        """当选择框改变时，更新动态参数名、说明文字、并重绘电路图"""
        selected_type = self.var_type.get()
        
        if selected_type == "RC低通滤波":
            self.lbl_p1_text.set("电阻 R (Ω):")
            self.lbl_p2_text.set("电容 C (F):")
            self.lbl_desc.config(text="电路形式：R串联，C并联到地")
            self.draw_rc_lpf()
            
        elif selected_type == "RC高通滤波":
            self.lbl_p1_text.set("电阻 R (Ω):")
            self.lbl_p2_text.set("电容 C (F):")
            self.lbl_desc.config(text="电路形式：C串联，R并联到地")
            self.draw_rc_hpf()
            
        elif selected_type == "LR低通滤波":
            self.lbl_p1_text.set("电阻 R (Ω):")
            self.lbl_p2_text.set("电感 L (H):")
            self.lbl_desc.config(text="电路形式：L串联，R并联到地")
            self.draw_lr_lpf()
            
        elif selected_type == "LR高通滤波":
            self.lbl_p1_text.set("电阻 R (Ω):")
            self.lbl_p2_text.set("电感 L (H):")
            self.lbl_desc.config(text="电路形式：R串联，L并联到地")
            self.draw_lr_hpf()
            
        elif selected_type == "LC低通滤波":
            self.lbl_p1_text.set("电感 L (H):")
            self.lbl_p2_text.set("电容 C (F):")
            self.lbl_desc.config(text="电路形式：L串联，C并联到地")
            self.draw_lc_lpf()
            
        self.calculate()

    def calculate(self, *args):
        try:
            f_str = self.var_f.get().strip()
            p1_str = self.var_p1.get().strip()
            p2_str = self.var_p2.get().strip()

            if not f_str or not p1_str or not p2_str:
                self.clear_outputs()
                return

            f = float(f_str)
            p1 = float(p1_str)
            p2 = float(p2_str)

            if p1 <= 0 or p2 <= 0 or f < 0:
                self.clear_outputs()
                return

            filter_type = self.var_type.get()

            # RC滤波器：p1=R, p2=C
            if filter_type in ["RC低通滤波", "RC高通滤波"]:
                R, C = p1, p2
                fc = 1 / (2 * math.pi * R * C)
                if filter_type == "RC低通滤波":
                    gain = 1 / math.sqrt(1 + (f / fc)**2)
                else:
                    gain = 0.0 if f == 0 else 1 / math.sqrt(1 + (fc / f)**2)

            # LR滤波器：p1=R, p2=L
            elif filter_type in ["LR低通滤波", "LR高通滤波"]:
                R, L = p1, p2
                fc = R / (2 * math.pi * L)
                if filter_type == "LR低通滤波":
                    gain = 1 / math.sqrt(1 + (f / fc)**2)
                else:
                    gain = 0.0 if f == 0 else 1 / math.sqrt(1 + (fc / f)**2)

            # LC滤波器：p1=L, p2=C
            elif filter_type == "LC低通滤波":
                L, C = p1, p2
                fc = 1 / (2 * math.pi * math.sqrt(L * C))
                if f == fc:
                    gain = float('inf') # LC谐振发生无穷大增益
                else:
                    gain = 1 / abs(1 - (f / fc)**2)

            # 更新结果
            self.var_fc.set(f"{fc:.4g}")
            if gain == float('inf'):
                self.var_A.set("无穷大 (谐振)")
            else:
                self.var_A.set(f"{gain:.4g}")

        except ValueError:
            self.clear_outputs()
        except Exception:
            self.clear_outputs()

    def clear_outputs(self):
        self.var_fc.set("")
        self.var_A.set("")

    # ================= Canvas 电路图绘制模块 =================
    circuit_color = "#374151"
    
    def _draw_base(self):
        """绘制基础走线及In/Out端点"""
        c = self.circuit_canvas
        c.delete("all")
        # In 端
        c.create_text(25, 30, text="In", font=("Arial", 10, "bold"), fill=self.circuit_color, anchor=tk.E)
        c.create_line(30, 30, 60, 30, width=2, fill=self.circuit_color)
        # Out 端与连接点
        c.create_line(100, 30, 200, 30, width=2, fill=self.circuit_color)
        c.create_text(205, 30, text="Out", font=("Arial", 10, "bold"), fill=self.circuit_color, anchor=tk.W)
        c.create_oval(147, 27, 153, 33, fill=self.circuit_color, outline=self.circuit_color) 
        # 纵向主支路与接地
        c.create_line(150, 30, 150, 50, width=2, fill=self.circuit_color)
        c.create_line(150, 90, 150, 100, width=2, fill=self.circuit_color)
        c.create_line(130, 100, 170, 100, width=2, fill=self.circuit_color)
        c.create_line(140, 105, 160, 105, width=2, fill=self.circuit_color)
        c.create_line(145, 110, 155, 110, width=2, fill=self.circuit_color)
        return c
    
    # —— 串联元件绘制 ——
    def _draw_series_R(self, c):
        c.create_rectangle(60, 20, 100, 40, fill="white", outline=self.circuit_color, width=2)
        c.create_text(80, 10, text="R", font=("Arial", 10, "italic"), fill=self.circuit_color)
        
    def _draw_series_C(self, c):
        c.create_line(75, 15, 75, 45, width=2, fill=self.circuit_color)
        c.create_line(85, 15, 85, 45, width=2, fill=self.circuit_color)
        c.create_text(80, 5, text="C", font=("Arial", 10, "italic"), fill=self.circuit_color)

    def _draw_series_L(self, c):
        # 电感线圈用连续弧表示
        c.create_arc(60, 20, 73, 40, start=0, extent=180, style=tk.ARC, outline=self.circuit_color, width=2)
        c.create_arc(73, 20, 86, 40, start=0, extent=180, style=tk.ARC, outline=self.circuit_color, width=2)
        c.create_arc(86, 20, 100, 40, start=0, extent=180, style=tk.ARC, outline=self.circuit_color, width=2)
        c.create_text(80, 10, text="L", font=("Arial", 10, "italic"), fill=self.circuit_color)

    # —— 并联元件绘制 ——
    def _draw_parallel_R(self, c):
        c.create_rectangle(140, 50, 160, 90, fill="white", outline=self.circuit_color, width=2)
        c.create_text(180, 70, text="R", font=("Arial", 10, "italic"), fill=self.circuit_color)

    def _draw_parallel_C(self, c):
        c.create_line(150, 50, 150, 65, width=2, fill=self.circuit_color)
        c.create_line(130, 65, 170, 65, width=2, fill=self.circuit_color)
        c.create_line(130, 75, 170, 75, width=2, fill=self.circuit_color)
        c.create_line(150, 75, 150, 90, width=2, fill=self.circuit_color)
        c.create_text(185, 70, text="C", font=("Arial", 10, "italic"), fill=self.circuit_color)

    def _draw_parallel_L(self, c):
        # 电感线圈垂直方向弧
        c.create_arc(140, 50, 160, 63, start=270, extent=180, style=tk.ARC, outline=self.circuit_color, width=2)
        c.create_arc(140, 63, 160, 76, start=270, extent=180, style=tk.ARC, outline=self.circuit_color, width=2)
        c.create_arc(140, 76, 160, 90, start=270, extent=180, style=tk.ARC, outline=self.circuit_color, width=2)
        c.create_text(180, 70, text="L", font=("Arial", 10, "italic"), fill=self.circuit_color)

    # —— 组合调用 ——
    def draw_rc_lpf(self):
        c = self._draw_base()
        self._draw_series_R(c)
        self._draw_parallel_C(c)

    def draw_rc_hpf(self):
        c = self._draw_base()
        self._draw_series_C(c)
        self._draw_parallel_R(c)

    def draw_lr_lpf(self):
        c = self._draw_base()
        self._draw_series_L(c)
        self._draw_parallel_R(c)

    def draw_lr_hpf(self):
        c = self._draw_base()
        self._draw_series_R(c)
        self._draw_parallel_L(c)

    def draw_lc_lpf(self):
        c = self._draw_base()
        self._draw_series_L(c)
        self._draw_parallel_C(c)

    # ================= 自定义标题栏事件处理 =================
    def start_move(self, event):
        self.x = event.x
        self.y = event.y

    def stop_move(self, event):
        self.x = None
        self.y = None

    def do_move(self, event):
        if self.x is not None and self.y is not None:
            deltax = event.x - self.x
            deltay = event.y - self.y
            x = self.winfo_x() + deltax
            y = self.winfo_y() + deltay
            self.geometry(f"+{x}+{y}")

    def minimize_window(self):
        self.overrideredirect(False)
        self.iconify()

    def on_map(self, event):
        if str(event.widget) == str(self):
            if self.state() == 'normal':
                self.overrideredirect(True)

if __name__ == "__main__":
    app = RCFilterCalculator()
    app.mainloop()