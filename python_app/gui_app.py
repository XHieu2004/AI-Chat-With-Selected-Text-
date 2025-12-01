import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import queue
import gemini_client

class AIApp:
    def __init__(self, master, message_queue):
        self.master = master
        self.message_queue = message_queue
        
        self.highlighted_text = ""
        
        # Create the pop-up window
        self.create_popup_window()
        
        # Start processing the queue
        self.master.after(100, self._process_queue)

    def create_popup_window(self):
        self.popup_window = tk.Toplevel(self.master)
        self.popup_window.title("Ask AI about Selected Text")
        self.popup_window.geometry("600x650")
        
        # Initially hide the window
        self.popup_window.withdraw()
        
        # Handle closing
        self.popup_window.protocol("WM_DELETE_WINDOW", self.hide_popup)

        # --- UI Components ---

        # Context Label
        tk.Label(self.popup_window, text="Highlighted Text (Context):", font=("Arial", 10, "bold")).pack(pady=(10, 0), anchor="w", padx=10)

        # Context Text Area
        self.context_text_area = scrolledtext.ScrolledText(self.popup_window, height=8, font=("Arial", 10), wrap=tk.WORD)
        self.context_text_area.pack(pady=5, padx=10, fill=tk.X)
        self.context_text_area.config(state=tk.DISABLED)
        
        # Question Label
        tk.Label(self.popup_window, text="Your Question:", font=("Arial", 10, "bold")).pack(pady=(10, 0), anchor="w", padx=10)

        # Question Entry
        self.question_entry = tk.Entry(self.popup_window, font=("Arial", 10))
        self.question_entry.pack(pady=5, padx=10, fill=tk.X)
        self.question_entry.bind("<Return>", self.ask_ai_from_event)

        # Ask Button
        self.ask_button = tk.Button(self.popup_window, text="Ask AI", command=self.ask_ai, bg="#007bff", fg="white", font=("Arial", 10, "bold"))
        self.ask_button.pack(pady=10)

        # Response Label
        tk.Label(self.popup_window, text="AI Response:", font=("Arial", 10, "bold")).pack(pady=(10, 0), anchor="w", padx=10)

        # Response Text Area
        self.response_text_area = scrolledtext.ScrolledText(self.popup_window, height=15, font=("Arial", 10), wrap=tk.WORD)
        self.response_text_area.pack(pady=5, padx=10, fill=tk.BOTH, expand=True)
        self.response_text_area.config(state=tk.DISABLED)

        # Status Bar
        self.status_label = tk.Label(self.popup_window, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)

    def show_popup(self):
        self.popup_window.deiconify()
        self.popup_window.lift()
        # Temporarily set to topmost to bring it to front, then disable to allow other windows to cover it
        self.popup_window.attributes('-topmost', True)
        self.popup_window.after_idle(self.popup_window.attributes, '-topmost', False)
        self.popup_window.focus_set()
        self.question_entry.focus_set()

    def hide_popup(self):
        self.popup_window.withdraw()

    def update_context(self, text):
        self.highlighted_text = text
        
        self.context_text_area.config(state=tk.NORMAL)
        self.context_text_area.delete(1.0, tk.END)
        self.context_text_area.insert(tk.END, text)
        self.context_text_area.config(state=tk.DISABLED)
        
        self.set_status("New context received.")
        
        # Clear previous response
        self.response_text_area.config(state=tk.NORMAL)
        self.response_text_area.delete(1.0, tk.END)
        self.response_text_area.config(state=tk.DISABLED)
        
        self.show_popup()

    def set_response(self, text):
        self.response_text_area.config(state=tk.NORMAL)
        self.response_text_area.delete(1.0, tk.END)
        self.response_text_area.insert(tk.END, text)
        self.response_text_area.config(state=tk.DISABLED)
        self.set_status("Ready.")

    def set_status(self, text):
        self.status_label.config(text=text)

    def ask_ai_from_event(self, event=None):
        self.ask_ai()

    def ask_ai(self):
        question = self.question_entry.get().strip()

        if not self.highlighted_text:
            messagebox.showwarning("Warning", "No context selected. Please highlight text in browser first.")
            return
        
        if not question:
            messagebox.showwarning("Warning", "Please enter a question.")
            return

        self.set_status("Asking Gemini...")
        self.ask_button.config(state=tk.DISABLED)
        
        # Clear previous response
        self.response_text_area.config(state=tk.NORMAL)
        self.response_text_area.delete(1.0, tk.END)
        self.response_text_area.insert(tk.END, "Loading...")
        self.response_text_area.config(state=tk.DISABLED)

        # Run in a separate thread
        threading.Thread(target=self._run_gemini_query, args=(self.highlighted_text, question), daemon=True).start()

    def _run_gemini_query(self, context, question):
        response = gemini_client.ask_gemini(context, question)
        # Put a callback in the queue to update UI on the main thread
        self.message_queue.put(lambda: self._post_gemini_response(response))

    def _post_gemini_response(self, response):
        self.set_response(response)
        self.ask_button.config(state=tk.NORMAL)

    def _process_queue(self):
        """
        Checks the message queue for new highlighted text or callbacks.
        """
        try:
            while True:
                item = self.message_queue.get_nowait()
                
                if isinstance(item, str):
                    # Legacy: just text
                    self.update_context(item)
                elif isinstance(item, dict):
                    # New format: {context, question}
                    context = item.get("context")
                    question = item.get("question")
                    self.update_context(context)
                    
                    if question:
                        self.question_entry.delete(0, tk.END)
                        self.question_entry.insert(0, question)
                        # Auto-trigger ask_ai
                        self.ask_ai()
                elif callable(item):
                    # It's a callback function (e.g., from the AI thread)
                    item()
                
                self.message_queue.task_done()
        except queue.Empty:
            pass
        
        # Schedule the next check
        self.master.after(100, self._process_queue)

    def on_closing(self):
        self.master.destroy()

