import tkinter as tk
from tkinter import font as tkfont
from tkinter import filedialog # 파일 선택창용
import tkinter.messagebox  # 팝업 메시지용
import socket
import threading
import queue
import os
import base64 # 파일 <-> 문자열 변환용

# --- 색상 팔레트 (카카오톡 PC 감성) ---
COLOR_YELLOW = "#FEE500"       # 카카오 메인 노란색
COLOR_BROWN = "#3C1E1E"        # 짙은 갈색
COLOR_BG = "#FFFFFF"           # 기본 흰색 배경
COLOR_SIDEBAR = "#ECECEC"      # 사이드바 회색
COLOR_CHAT_BG = "#B2C7D9"      # 채팅방 하늘색 배경
COLOR_MY_BUBBLE = "#FEE500"    # 내 말풍선 색
COLOR_FRIEND_BUBBLE = "#FFFFFF"# 친구 말풍선 색
COLOR_NAME_TEXT = "#555555"    # 친구 이름 색
COLOR_ERROR = "#E65A4D"        # 에러 메시지
COLOR_FILE_TEXT = "#0000FF"    # 파일명 링크 색상 느낌

# --- 서버 설정 ---
SERVER_HOST = 'localhost'
SERVER_PORT = 2500
BUFFER_SIZE = 1048576 # 1MB

class KakaotalkApp:
    def __init__(self, master):
        self.master = master
        self.master.title("KakaoTalk")
        self.master.geometry("380x600")
        self.master.resizable(True, True)
        self.master.config(bg=COLOR_BG)
        
        self.default_font = tkfont.Font(family="Malgun Gothic", size=10)
        
        # --- 변수 초기화 ---
        self.current_user_id = ""
        self.members = [] 
        self.active_chat_windows = {} 

        self.client_socket = None
        self.message_queue = queue.Queue()
        
        # Tkinter Variables
        self.id_var = tk.StringVar()
        self.pw_var = tk.StringVar()
        self.status_var = tk.StringVar()
        self.signup_name_var = tk.StringVar()
        self.signup_id_var = tk.StringVar()
        self.signup_pw_var = tk.StringVar()
        self.signup_pw2_var = tk.StringVar()
        self.signup_status_var = tk.StringVar()
        self.change_pw_status_var = tk.StringVar()
        
        # Frame Setup
        container = tk.Frame(master)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (LoginPage, SignupPage, FriendsListPage):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LoginPage")
        self.connect_to_server()
        self.master.after(100, self.process_server_messages)
        self.master.protocol("WM_DELETE_WINDOW", self.on_closing)

    # --- 네트워크 로직 ---
    def connect_to_server(self):
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((SERVER_HOST, SERVER_PORT))
            # self.status_var.set("서버 연결됨")
            print(f"--- 서버 연결 성공 ({SERVER_HOST}:{SERVER_PORT}) ---")
            threading.Thread(target=self.receive_messages, daemon=True).start()
        except Exception as e:
            # self.status_var.set("서버 연결 실패")
            print(f"--- 연결 실패: {e} ---")

    def receive_messages(self):
        while True:
            if not self.client_socket: break
            try:
                data = self.client_socket.recv(BUFFER_SIZE)
                if not data:
                    print("--- 서버 연결 끊김 (No Data) ---")
                    self.message_queue.put("SERVER_DISCONNECTED"); break
                
                message = data.decode('utf-8')

                # 파일 데이터 수신 처리 (5번 프로토콜)
                if message.startswith("5/"):
                    parts = message.split('/', 4)
                    if len(parts) >= 4:
                        try:
                            expected_size = int(parts[3])
                            current_data_len = len(parts[4]) if len(parts) > 4 else 0
                            while current_data_len < expected_size:
                                more_data = self.client_socket.recv(BUFFER_SIZE)
                                if not more_data: break
                                more_text = more_data.decode('utf-8')
                                message += more_text
                                current_data_len += len(more_text)
                        except ValueError: pass

                self.message_queue.put(message)

            except Exception as e:
                print(f"--- 수신 에러: {e} ---")
                self.message_queue.put("SERVER_DISCONNECTED"); break
        
        if self.client_socket: self.client_socket.close()

    def send_message(self, message):
        if self.client_socket:
            try: 
                self.client_socket.sendall(message.encode('utf-8'))
            except Exception as e: 
                print(f"--- 전송 에러: {e} ---")
                self.message_queue.put("SERVER_DISCONNECTED")

    def process_server_messages(self):
        try:
            while not self.message_queue.empty():
                msg = self.message_queue.get_nowait()
                if msg == "SERVER_DISCONNECTED":
                    self.status_var.set("연결 끊김")
                    self.client_socket = None
                    self.show_frame("LoginPage")
                    break
                self.handle_server_command(msg)
        except queue.Empty: pass
        try: self.master.after(100, self.process_server_messages)
        except tk.TclError: pass

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        if page_name == "LoginPage":
            self.current_user_id = ""
            self.active_chat_windows.clear()
            self.master.geometry("380x600")
        elif page_name == "FriendsListPage":
            self.master.geometry("400x650")
        frame.tkraise()

    # =========================================================================
    # handle_server_command
    # =========================================================================
    def handle_server_command(self, message):
        try:
            parts = message.split('/', 4) 
            cmd = parts[0]
            
            # [디버깅] 서버가 무슨 말을 하는지 콘솔에 출력!
            if cmd == '1':
                print(f"[DEBUG_SIGNUP] 서버 응답: {message}")

            if cmd == '1': # 회원가입 응답
                # parts[0]=cmd, parts[1]=성공여부(0/1), parts[2]=메시지
                if len(parts) < 2: return 

                result_code = parts[1] # '1' 또는 '0'

                if result_code == '1': # 성공
                    self.signup_status_var.set("✅ 회원가입 성공! 잠시 후 이동...")
                    
                    # 입력창 초기화
                    self.signup_name_var.set("")
                    self.signup_id_var.set("")
                    self.signup_pw_var.set("")
                    self.signup_pw2_var.set("")
                    
                    self.master.after(1500, lambda: self.show_frame("LoginPage"))

                elif result_code == '0': # 실패
                    # 서버가 보낸 메시지를 그대로 사용
                    if len(parts) > 2:
                        server_msg = parts[2]
                    else:
                        server_msg = "알 수 없는 서버 오류"
                    
                    self.signup_status_var.set(f"⛔ {server_msg}")

            elif cmd == '2': # 로그인
                if parts[1] == '1':
                    self.current_user_id = self.id_var.get().strip()
                    self.status_var.set("")
                    user_list = "/".join(parts[2:]) if len(parts)>2 else ""
                    self.members = []
                    if user_list:
                        for f in user_list.split(','):
                            fp = f.split('/')
                            if len(fp)==3:
                                try: unread=int(fp[2])
                                except: unread=0
                                self.members.append({"id":fp[0].strip(), "name":fp[1].strip(), "unread":unread})
                    self.frames["FriendsListPage"].update_friends_list()
                    self.show_frame("FriendsListPage")
                else: 
                    # 로그인 실패 메시지 표시
                    self.status_var.set(parts[2] if len(parts)>2 else "로그인 실패")

            elif cmd == '3': # 실시간 메시지 수신
                sender_id = parts[1].strip()
                content = "/".join(parts[2:])
                
                sender_name = sender_id
                for m in self.members:
                    if m['id'] == sender_id: sender_name = m['name']; break
                
                if sender_id in self.active_chat_windows:
                    self.append_message(sender_id, sender_name, content, is_me=False)
                else:
                    for m in self.members:
                        if m['id'] == sender_id: m['unread'] = m.get('unread',0) + 1; break
                    self.frames["FriendsListPage"].update_friends_list()

            elif cmd == '4': # 비번 변경
                is_success = (parts[1] == '1')
                if is_success: self.change_pw_status_var.set("성공")
                else: self.change_pw_status_var.set(parts[2] if len(parts) > 2 else "변경 실패")

            elif cmd == '5': # 파일 데이터 다운로드 완료
                sender_id = parts[1].strip()
                filename = parts[2]
                file_data_b64 = parts[4] if len(parts) > 4 else ""
                
                save_name = f"downloaded_{filename}"
                try:
                    missing_padding = len(file_data_b64) % 4
                    if missing_padding: file_data_b64 += '=' * (4 - missing_padding)
                    with open(save_name, 'wb') as f:
                        f.write(base64.b64decode(file_data_b64))
                    display_msg = f"💾 저장 완료\n파일: {filename}\n경로: {os.path.abspath(save_name)}"
                except Exception as e:
                    display_msg = f"❌ 저장 실패\n{filename}\n{e}"

                sender_name = sender_id
                for m in self.members:
                    if m['id'] == sender_id: sender_name = m['name']; break

                if sender_id in self.active_chat_windows:
                    self.append_message(sender_id, sender_name, display_msg, is_me=False, is_file=True)

            elif cmd == '7': # 실시간 파일 알림 (다운로드 버튼)
                sender_id = parts[1].strip()
                filename = parts[2].strip()
                sender_name = sender_id
                for m in self.members:
                    if m['id'] == sender_id: sender_name = m['name']; break
                
                if sender_id in self.active_chat_windows:
                    self.append_file_notification(sender_id, sender_name, filename)
                else:
                    for m in self.members:
                        if m['id'] == sender_id: m['unread'] = m.get('unread',0) + 1; break
                    self.frames["FriendsListPage"].update_friends_list()

            # -----------------------------------------------------------------
            # 6번: 대화 내역 불러오기
            # -----------------------------------------------------------------
            elif cmd == '6':
                if len(parts)<2: return
                partner_id = parts[1].strip()
                history = "/".join(parts[2:]) if len(parts)>2 else ""
                
                if partner_id in self.active_chat_windows:
                    display = self.active_chat_windows[partner_id]['display']
                    display.config(state="normal")
                    display.delete('1.0', "end")
                    display.config(state="disabled")

                    lines = history.split('\n')
                    for line in lines:
                        if not line: continue
                        
                        if "," not in line: continue 
                        msg_type, rest = line.split(",", 1)
                        
                        if ":" not in rest: continue
                        sender_id_in_history, content = rest.split(":", 1)
                        sender_id_in_history = sender_id_in_history.strip()
                        content = content.strip()

                        is_me = (sender_id_in_history == self.current_user_id)
                        
                        sender_name = sender_id_in_history
                        for m in self.members:
                            if m['id'] == sender_id_in_history: sender_name = m['name']; break

                        if msg_type == 'm':
                            self.append_message(partner_id, sender_name, content, is_me=is_me)
                        
                        elif msg_type == 'f':
                            if is_me:
                                display_msg = f"📁 파일 전송함\n이름: {content}"
                                self.append_message(partner_id, "나", display_msg, is_me=True, is_file=True)
                            else:
                                self.append_file_notification(partner_id, sender_name, content)

        except Exception as e:
            print(f"명령 처리 중 에러: {e}")

    # --- UI 메시지 표시 ---
    def append_message(self, window_id, sender_name, message, is_me, is_file=False):
        if window_id not in self.active_chat_windows: return
        
        chat_data = self.active_chat_windows[window_id]
        display = chat_data['display']
        display.config(state="normal")
        
        bubble_tag = "my_bubble" if is_me else "friend_bubble"
        align_tag = "right_align" if is_me else ""
        
        msg_text = message + "\n"

        if is_me:
            display.insert("end", "\n", "spacing_small") 
            display.insert("end", msg_text, (bubble_tag, align_tag))
        else:
            display.insert("end", "\n", "spacing_small")
            avatar = tk.Canvas(display, width=35, height=35, bg=COLOR_CHAT_BG, highlightthickness=0)
            avatar.create_oval(2, 2, 33, 33, fill="#FFFFFF", outline="#DEDEDE") 
            avatar.create_oval(10, 8, 24, 22, fill="#DEDEDE", outline="") 
            avatar.create_arc(4, 38, 30, 15, start=0, extent=180, fill="#DEDEDE", outline="")
            display.window_create("end", window=avatar)
            display.insert("end", "  " + sender_name + "\n", "name_text")
            
            if is_file:
                display.insert("end", msg_text, (bubble_tag, "file_style"))
            else:
                display.insert("end", msg_text, bubble_tag)
            
        display.config(state="disabled")
        display.see("end")

    # [UI] 파일 알림(다운로드 버튼)
    def append_file_notification(self, window_id, sender_name, filename):
        if window_id not in self.active_chat_windows: return
        
        chat_data = self.active_chat_windows[window_id]
        display = chat_data['display']
        display.config(state="normal")
        
        display.insert("end", "\n", "spacing_small")
        
        avatar = tk.Canvas(display, width=35, height=35, bg=COLOR_CHAT_BG, highlightthickness=0)
        avatar.create_oval(2, 2, 33, 33, fill="#FFFFFF", outline="#DEDEDE") 
        avatar.create_oval(10, 8, 24, 22, fill="#DEDEDE", outline="") 
        avatar.create_arc(4, 38, 30, 15, start=0, extent=180, fill="#DEDEDE", outline="")
        display.window_create("end", window=avatar)
        
        display.insert("end", "  " + sender_name + "\n", "name_text")

        file_frame = tk.Frame(display, bg=COLOR_FRIEND_BUBBLE, bd=1, relief="solid", padx=5, pady=5)
        
        tk.Label(file_frame, text="📁 파일 도착", bg=COLOR_FRIEND_BUBBLE, font=("Malgun Gothic", 9, "bold")).pack(anchor="w")
        tk.Label(file_frame, text=filename, bg=COLOR_FRIEND_BUBBLE, fg="blue", font=("Malgun Gothic", 9)).pack(anchor="w")
        
        def request_download():
            print(f"다운로드 요청: {filename} from {window_id}")
            self.send_message(f"7/{window_id}/{filename}")
            btn_down.config(state="disabled", text="요청됨...")

        btn_down = tk.Button(file_frame, text="⬇ 다운로드", command=request_download, 
                             bg="#EEE", bd=1, font=("Malgun Gothic", 8), cursor="hand2")
        btn_down.pack(fill="x", pady=(5,0))
        
        display.window_create("end", window=file_frame)
        display.insert("end", "\n") 

        display.config(state="disabled")
        display.see("end")

    # --- 채팅창 열기  ---
    def open_chat_window(self, target_id, target_name):
        if target_id in self.active_chat_windows:
            self.active_chat_windows[target_id]['popup'].lift()
            return

        popup = tk.Toplevel(self.master)
        popup.title(target_name)
        popup.geometry("380x600")
        popup.config(bg=COLOR_CHAT_BG)

        for m in self.members:
            if m['id'] == target_id: m['unread'] = 0; break
        self.frames["FriendsListPage"].update_friends_list()

        # 툴바, 검색 기능 등 
        top_toolbar = tk.Frame(popup, bg=COLOR_CHAT_BG, height=30)
        top_toolbar.pack(side="top", fill="x")

        search_frame = tk.Frame(popup, bg="#EEE", pady=5)
        search_var = tk.StringVar()
        search_var.trace_add("write", lambda *args: lbl_search_status.config(text=""))
        entry_search = tk.Entry(search_frame, textvariable=search_var, font=("Malgun Gothic", 9), width=15)
        entry_search.pack(side="left", padx=(10, 5))
        lbl_search_status = tk.Label(search_frame, text="", fg=COLOR_ERROR, bg="#EEE", font=("Malgun Gothic", 8, "bold"))
        lbl_search_status.pack(side="right", padx=(0, 10))
        last_search_pos = ["1.0"] 

        # 텍스트 하이라이트 함수
        def highlight_text(pos, keyword):
            lbl_search_status.config(text="")
            display.tag_remove("search_highlight", "1.0", "end")
            
            # 단어의 끝 위치 계산
            end_pos = f"{pos}+{len(keyword)}c"
            
            display.tag_add("search_highlight", pos, end_pos)
            display.tag_raise("search_highlight")
            display.see(pos)
            
            # 다음 검색(아래로)을 위해 '끝' 위치 저장
            last_search_pos[0] = end_pos 

        # 아래로 찾기 (Next)
        def find_next(event=None):
            keyword = search_var.get()
            if not keyword: return
            lbl_search_status.config(text="")
            
            # 현재 하이라이트가 있다면 그 끝에서부터, 없다면 처음(1.0)부터
            start_pos = last_search_pos[0]
            
            wrapped = False # 한 바퀴 돌았는지 체크용

            while True:
                pos = display.search(keyword, start_pos, stopindex="end", nocase=True)
                
                # 못 찾았으면 처음부터 다시 검색 (Wrap around)
                if not pos:
                    if wrapped: # 이미 한 바퀴 돌았는데도 없으면 종료
                        lbl_search_status.config(text="결과 없음")
                        break
                    pos = display.search(keyword, "1.0", stopindex="end", nocase=True)
                    wrapped = True
                    if not pos:
                        lbl_search_status.config(text="결과 없음")
                        break

                # 현재 위치가 '이름(name_text)' 태그인지 확인 (이름은 건너뛰기)
                tags = display.tag_names(pos)
                if "name_text" in tags:
                    start_pos = f"{pos}+1c" # 이름이면 한 글자 뒤부터 다시 검색
                    continue
                else:
                    highlight_text(pos, keyword)
                    break

        # 위로 찾기 (Prev) - 핵심 수정 부분
        def find_prev(event=None):
            keyword = search_var.get()
            if not keyword: return
            lbl_search_status.config(text="")
            
            # 1. 현재 하이라이트 된 태그의 '시작' 위치를 가져옴
            ranges = display.tag_ranges("search_highlight")
            if ranges:
                # 현재 선택된 단어의 '맨 앞' 위치 (여기서부터 위로 훑어야 함)
                start_search = ranges[0]
            else:
                # 선택된 게 없으면 문서 맨 끝("end")부터 검색
                start_search = "end"
            
            wrapped = False

            while True:
                # backwards=True: start_search 위치보다 '앞쪽' 내용을 검색함
                pos = display.search(keyword, start_search, stopindex="1.0", backwards=True, nocase=True)
                
                # 못 찾았으면 맨 끝(end)부터 다시 검색 (Wrap around)
                if not pos:
                    if wrapped:
                        lbl_search_status.config(text="결과 없음")
                        break
                    pos = display.search(keyword, "end", stopindex="1.0", backwards=True, nocase=True)
                    wrapped = True
                    if not pos:
                        lbl_search_status.config(text="결과 없음")
                        break
                
                # 이름(name_text)인지 확인
                tags = display.tag_names(pos)
                if "name_text" in tags:
                    # 이름이면 그 위치(pos)를 기준으로 다시 위로 검색
                    start_search = pos 
                    continue
                else:
                    highlight_text(pos, keyword)
                    break

        btn_prev = tk.Button(search_frame, text="∧", command=find_prev, bg="white", bd=1, relief="solid", font=("Malgun Gothic", 8), width=2)
        btn_prev.pack(side="left", padx=1)
        btn_next = tk.Button(search_frame, text="∨", command=find_next, bg="white", bd=1, relief="solid", font=("Malgun Gothic", 8), width=2)
        btn_next.pack(side="left", padx=1)
        def close_search():
            search_frame.pack_forget()
            display.tag_remove("search_highlight", "1.0", "end")
            lbl_search_status.config(text="")
            display.see("end")
        btn_close_search = tk.Button(search_frame, text="X", command=close_search, bg="white", bd=0, fg="red")
        btn_close_search.pack(side="right", padx=5)
        entry_search.bind("<Return>", find_next)
        entry_search.bind("<Shift-Return>", find_prev)
        def toggle_search_bar(event=None):
            if search_frame.winfo_ismapped(): close_search()
            else:
                search_frame.pack(side="top", fill="x", before=chat_frame)
                entry_search.focus_set()
                last_search_pos[0] = "1.0"
        btn_show_search = tk.Button(top_toolbar, text="🔍", command=toggle_search_bar, 
                                    bg=COLOR_CHAT_BG, bd=0, font=("Arial", 12), cursor="hand2")
        btn_show_search.pack(side="right", padx=10)
        popup.bind("<Control-f>", toggle_search_bar)

        # 채팅 표시 영역
        chat_frame = tk.Frame(popup, bg=COLOR_CHAT_BG)
        chat_frame.pack(fill="both", expand=True)
        scrollbar = tk.Scrollbar(chat_frame, bg=COLOR_CHAT_BG, troughcolor=COLOR_CHAT_BG, width=12)
        scrollbar.pack(side="right", fill="y")
        display = tk.Text(chat_frame, wrap="word", state="disabled", yscrollcommand=scrollbar.set,
                          bg=COLOR_CHAT_BG, bd=0, padx=15, pady=15, font=("Malgun Gothic", 10))
        display.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=display.yview)

        display.tag_configure("search_highlight", background="#FF9900", foreground="white") 
        display.tag_configure("my_bubble", background=COLOR_MY_BUBBLE, foreground=COLOR_BROWN,
                              justify='left', lmargin1=100, lmargin2=100, rmargin=20, spacing1=5, spacing3=5, relief="flat")
        display.tag_configure("right_align", justify='right')
        display.tag_configure("friend_bubble", background=COLOR_FRIEND_BUBBLE, foreground="black",
                              lmargin1=55, lmargin2=55, rmargin=80, spacing1=5, spacing3=5, relief="flat")
        display.tag_configure("name_text", foreground=COLOR_NAME_TEXT, font=("Malgun Gothic", 9),
                              lmargin1=55, lmargin2=55, spacing1=0, spacing3=2)
        display.tag_configure("spacing_small", font=("Arial", 4))
        display.tag_configure("file_style", foreground=COLOR_FILE_TEXT)

        input_area = tk.Frame(popup, bg="white", height=50)
        input_area.pack(side="bottom", fill="x")
        tk.Frame(input_area, bg="#DDDDDD", height=1).pack(fill="x", side="top")

        # 파일 전송 (5번 프로토콜)
        def send_file_action():
            file_path = filedialog.askopenfilename(title="전송할 파일을 선택하세요")
            if not file_path: return
            try:
                filename = os.path.basename(file_path)
                with open(file_path, "rb") as f:
                    encoded_str = base64.b64encode(f.read()).decode('utf-8')
                encoded_size = len(encoded_str)
                self.send_message(f"5/{target_id}/{filename}/{encoded_size}/{encoded_str}")
                display_msg = f"📁 파일 전송함\n이름: {filename}\n(상대방이 다운로드 가능)"
                self.append_message(target_id, "나", display_msg, is_me=True, is_file=True)
            except Exception as e:
                print(f"파일 전송 실패: {e}")

        file_btn = tk.Button(input_area, text="+", command=send_file_action,
                             bg="white", fg="#888", bd=0, font=("Arial", 12, "bold"), cursor="hand2")
        file_btn.pack(side="left", padx=(10, 0), pady=10)

        entry = tk.Text(input_area, font=("Malgun Gothic", 10), bd=0, height=3, bg="white")
        def send_msg_event(event=None):
            msg = entry.get("1.0", "end-1c").strip()
            if not msg: return "break"
            self.send_message(f"3/{target_id}/{msg}")
            self.append_message(target_id, "나", msg, is_me=True)
            entry.delete("1.0", "end")
            return "break"

        send_btn = tk.Button(input_area, text="전송", command=send_msg_event, 
                             bg=COLOR_YELLOW, fg=COLOR_BROWN, bd=0, font=("Malgun Gothic", 9, "bold"), activebackground="#ECD400", cursor="hand2")
        send_btn.pack(side="right", padx=10, pady=10, ipadx=10, ipady=5)
        entry.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        entry.bind("<Return>", send_msg_event)

        self.active_chat_windows[target_id] = {'popup': popup, 'display': display}
        # 채팅창을 열 때 대화 내역 요청 (6번)
        self.send_message(f"6/{target_id}") 
        popup.protocol("WM_DELETE_WINDOW", lambda: (self.active_chat_windows.pop(target_id, None), popup.destroy()))

    # --- 로그아웃 등 기타 기능 ---
    def logout(self):
        self.current_user_id = ""
        self.active_chat_windows.clear()
        self.id_var.set("")
        self.pw_var.set("")
        self.status_var.set("로그아웃 되었습니다.")
        self.show_frame("LoginPage")
        print("--- 로그아웃 ---")

    def open_change_password_window(self):
        try:
            pw_popup = tk.Toplevel(self.master)
            pw_popup.title("비밀번호 변경")
            pw_popup.geometry("300x300")
            pw_popup.config(bg="white")
            tk.Label(pw_popup, text="비밀번호 변경", font=("Malgun Gothic", 12, "bold"), bg="white").pack(pady=15)
            frame = tk.Frame(pw_popup, bg="white")
            frame.pack(padx=20, fill="x")
            curr_pw_var = tk.StringVar()
            new_pw_var = tk.StringVar()
            new_pw2_var = tk.StringVar()
            def add_input(lbl, var):
                tk.Label(frame, text=lbl, bg="white", font=("Malgun Gothic", 9)).pack(anchor="w", pady=(5,0))
                tk.Entry(frame, textvariable=var, show="*", relief="solid", bd=1).pack(fill="x", ipady=3)
            add_input("현재 비밀번호", curr_pw_var)
            add_input("새 비밀번호", new_pw_var)
            add_input("새 비밀번호 확인", new_pw2_var)
            status_lbl = tk.Label(pw_popup, text="", fg="red", bg="white", font=("Malgun Gothic", 8))
            status_lbl.pack(pady=5)
            def request_change():
                cp = curr_pw_var.get()
                np = new_pw_var.get()
                np2 = new_pw2_var.get()
                if not cp or not np:
                    status_lbl.config(text="빈칸을 입력해주세요.")
                    return
                if np != np2:
                    status_lbl.config(text="새 비밀번호가 일치하지 않습니다.")
                    return
                self.send_message(f"4/{np}")
                self.change_pw_status_var.set("") 
                def check_result():
                    res = self.change_pw_status_var.get()
                    if res == "성공":
                        tkinter.messagebox.showinfo("알림", "비밀번호가 변경되었습니다.\n다시 로그인해주세요.")
                        pw_popup.destroy()
                        self.logout()
                    elif res:
                        status_lbl.config(text=res)
                    else:
                        pw_popup.after(100, check_result)
                check_result()
            tk.Button(pw_popup, text="변경하기", command=request_change, bg=COLOR_YELLOW, bd=0).pack(fill="x", padx=20, pady=10)
        except Exception as e: print(f"에러 발생: {e}")

    def login(self): self.send_message(f"2/{self.id_var.get()}/{self.pw_var.get()}")
    
    # -----------------------------------------------------------
    # 회원가입 요청 함수
    # 공백을 제거하고, 서버로 보내기 전에 비번 2개가 같은지 먼저 확인
    # -----------------------------------------------------------
    def signup(self):
        # 입력값 가져오기 (양쪽 공백 제거 .strip() 추가)
        name = self.signup_name_var.get().strip()
        user_id = self.signup_id_var.get().strip()
        pw1 = self.signup_pw_var.get().strip()
        pw2 = self.signup_pw2_var.get().strip()

        # 빈칸 체크
        if not name or not user_id or not pw1 or not pw2:
            self.signup_status_var.set("모든 칸을 입력해주세요.")
            return

        # 비밀번호 일치 확인 (클라이언트 체크)
        if pw1 == pw2:
            # 일치하면 서버로 전송
            self.send_message(f"1/{user_id}/{pw1}/{name}")
            self.signup_status_var.set("서버 응답 대기 중...") 
        else:
            # 클라이언트 내부 불일치 (문구를 확실히 구분)
            self.signup_status_var.set("❌ [입력오류] 비밀번호가 일치하지 않습니다.")

    def on_closing(self):
        if self.client_socket: 
            try: self.client_socket.shutdown(socket.SHUT_RDWR); self.client_socket.close()
            except: pass
        self.master.destroy()

# --- UI 프레임 클래스들 ---
class LoginPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_YELLOW)
        self.controller = controller
        center = tk.Frame(self, bg=COLOR_YELLOW)
        center.place(relx=0.5, rely=0.4, anchor="center")
        tk.Label(center, text="TALK", font=("Arial", 40, "bold"), bg=COLOR_YELLOW, fg=COLOR_BROWN).pack(pady=20)
        tk.Entry(center, textvariable=controller.id_var, font=("Malgun Gothic", 11), relief="flat").pack(ipady=5, fill="x", pady=2)
        tk.Entry(center, textvariable=controller.pw_var, show="*", font=("Malgun Gothic", 11), relief="flat").pack(ipady=5, fill="x", pady=2)
        tk.Label(center, textvariable=controller.status_var, bg=COLOR_YELLOW, fg=COLOR_ERROR).pack(pady=5)
        tk.Button(center, text="로그인", command=controller.login, bg=COLOR_BROWN, fg="white", bd=0, font=("Malgun Gothic", 10)).pack(fill="x", ipady=5, pady=5)
        tk.Button(center, text="회원가입", command=lambda: controller.show_frame("SignupPage"), bg=COLOR_YELLOW, bd=0).pack()

class SignupPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="white")
        tk.Label(self, text="회원가입", font=("Malgun Gothic", 15), bg="white").pack(pady=20)
        
        form = tk.Frame(self, bg="white")
        form.pack(padx=40)
        
        def ent(lbl, var, is_pw=False): 
            tk.Label(form, text=lbl, bg="white").pack(anchor="w")
            tk.Entry(form, textvariable=var, relief="solid", bd=1, show="*" if is_pw else None).pack(fill="x", ipady=3, pady=(0,10))
            
        ent("이름", controller.signup_name_var)
        ent("ID", controller.signup_id_var)
        ent("PW", controller.signup_pw_var, is_pw=True)
        ent("PW확인", controller.signup_pw2_var, is_pw=True)

        tk.Label(self, textvariable=controller.signup_status_var, fg=COLOR_ERROR, bg="white", font=("Malgun Gothic", 9)).pack(pady=(0, 5))
        tk.Button(self, text="가입", command=controller.signup, bg=COLOR_YELLOW, bd=0).pack(fill="x", padx=40, pady=5)
        tk.Button(self, text="취소", command=lambda: controller.show_frame("LoginPage"), bg="white", bd=0).pack(pady=5)

class FriendsListPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLOR_BG)
        self.controller = controller
        sidebar = tk.Frame(self, bg=COLOR_SIDEBAR, width=60)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False) 
        tk.Label(sidebar, text="👤", bg=COLOR_SIDEBAR, font=("Arial", 20), cursor="hand2").place(x=15, y=20)
        tk.Label(sidebar, text="💬", bg=COLOR_SIDEBAR, font=("Arial", 20), fg="#AAA", cursor="hand2").place(x=15, y=80)
        bottom_menu = tk.Frame(sidebar, bg=COLOR_SIDEBAR)
        bottom_menu.pack(side="bottom", fill="x", pady=20)
        btn_pw = tk.Button(bottom_menu, text="🔒", command=controller.open_change_password_window,
                           bg=COLOR_SIDEBAR, bd=0, font=("Arial", 16), fg="#555", activebackground="#DDD", cursor="hand2")
        btn_pw.pack(side="top", pady=10)
        btn_logout = tk.Button(bottom_menu, text="🚪", command=controller.logout,
                               bg=COLOR_SIDEBAR, bd=0, font=("Arial", 16), fg="#555", activebackground="#DDD", cursor="hand2")
        btn_logout.pack(side="top", pady=10)
        main = tk.Frame(self, bg=COLOR_BG)
        main.pack(side="right", fill="both", expand=True)
        tk.Label(main, text="친구", font=("Malgun Gothic", 18, "bold"), bg=COLOR_BG).pack(anchor="w", padx=20, pady=20)
        self.list_frame = tk.Frame(main, bg=COLOR_BG)
        self.list_frame.pack(fill="both", expand=True, padx=10)

    def update_friends_list(self):
        for w in self.list_frame.winfo_children(): w.destroy()
        me_frame = tk.Frame(self.list_frame, bg=COLOR_BG)
        me_frame.pack(fill="x", pady=10)
        self.draw_avatar(me_frame, 50).pack(side="left", padx=10)
        my_name = self.controller.current_user_id
        for m in self.controller.members:
            if m['id'] == self.controller.current_user_id: my_name = m['name']; break
        tk.Label(me_frame, text=my_name, font=("Malgun Gothic", 11, "bold"), bg=COLOR_BG).pack(side="left")
        tk.Frame(self.list_frame, bg="#EEE", height=1).pack(fill="x", pady=5)
        tk.Label(self.list_frame, text=f"친구 {len(self.controller.members)-1}", bg=COLOR_BG, fg="#AAA", font=("Malgun Gothic", 9)).pack(anchor="w", padx=10, pady=(0, 5))
        for m in self.controller.members:
            if m['id'] == self.controller.current_user_id: continue
            f_frame = tk.Frame(self.list_frame, bg=COLOR_BG, pady=5)
            f_frame.pack(fill="x")
            cmd = lambda e, uid=m['id'], uname=m['name']: self.controller.open_chat_window(uid, uname)
            f_frame.bind("<Double-Button-1>", cmd)
            av = self.draw_avatar(f_frame, 40)
            av.pack(side="left", padx=10)
            av.bind("<Double-Button-1>", cmd)
            lbl = tk.Label(f_frame, text=m['name'], font=("Malgun Gothic", 10), bg=COLOR_BG)
            lbl.pack(side="left")
            lbl.bind("<Double-Button-1>", cmd)
            if m['unread'] > 0: 
                tk.Label(f_frame, text=str(m['unread']), bg=COLOR_ERROR, fg="white", font=("Arial", 8, "bold"), padx=6, pady=2).pack(side="right", padx=10)

    def draw_avatar(self, parent, size):
        cv = tk.Canvas(parent, width=size, height=size, bg=COLOR_BG, highlightthickness=0)
        cv.create_oval(1, 1, size-1, size-1, fill="#EEEEEE", outline="")
        head_r = size // 3.5
        body_w = size // 1.5
        center = size // 2
        cv.create_oval(center-head_r, size*0.2, center+head_r, size*0.2 + head_r*2, fill="#D6D6D6", outline="")
        cv.create_arc(center-body_w/2, size, center+body_w/2, size*0.5, start=0, extent=180, fill="#D6D6D6", outline="")
        return cv

if __name__ == "__main__":
    root = tk.Tk()
    app = KakaotalkApp(root)
    root.mainloop()