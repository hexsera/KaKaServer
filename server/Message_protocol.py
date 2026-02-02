import singup_logic
import user_logic
import base64

class MessageProtocol:
    def __init__(self):
        self.process_obj = ProcessClass()
        pass

    def server_message_decode(self, message):
        """
        서버 -> 클라이언트 메세지 디코드
        회원가입 : [1/0/오류메시지] [1/1]가입완료
        로그인 승인여부 : [2/0/오류메시지] [2/1/사용자목록(아이디/이름/안읽은 메시지개수...)]
        메시지 수신 : [3/보낸사람아이디/메시지]
        비밀번호 변경 승인 여부 : [4/0/오류메시지] [4/1] 성공 
        파일전송 : [5/보낸사람 아이디/파일명/파일사이즈/파일]
        사서함 전송 : [6/상대 아이디/사서함파일] *수정됨
        파일 메시지 : [7/보낸사람id/파일이름]
        """
        message_str = message.decode('utf-8')
        message_array = message_str.split("/")


        if message_array[0] == "1":
            if message_array[1] == "0":
                #회원 1/0
                print("처리 1/0")
                pass
            else:
                #회원 1/1
                print("처리 1/1")
                pass
            pass
        elif message_array[0] == "2":
            if message_array[1] == "0":
                #로그인 2/0
                print("처리 2/0")
                pass
            else:
                #로그인 2/1
                print("처리 2/1")
                pass
            pass
        elif message_array[0] == "3":
            print("처리 3")
            #메시지 수신
            pass
        elif message_array[0] == "4":
            if message_array[1] == "0":
                print("처리 4/0")
                #비밀번호 변경 4/0
                pass
            else:
                #비밀번호 변경 4/1
                print("처리 4/1")
                pass
            pass
        elif message_array[0] == "5":
            #파일전송
            print("처리 5")
            pass
        elif message_array[0] == "6":
            #사서함 전송
            print("처리 6")
            pass

        pass
    pass

    #서버 -> 클라이언트 메세지 인코드들
    def server_signup_encode(self, message = ""): #회원가입
        return_message = ""
        if message == "":
            return_message = "1/1"
        else:
            return_message = "1/0/"+message
        
        return return_message.encode('utf-8')
    
    def server_login_encode(self, my_id, message = "", users=None): #로그인
        return_message = ""
        if message != "":
            #print("받은 메시지:" + message + "끝")
            return_message = "2/0/" + message
        else:
            user_str = ""
            for i in users:
                num = self.process_obj.user_db.Get_unread_line(my_id, i["id"])
                user_str += i["id"] + "/" + i["name"] + "/" + str(num) + ","

            user_str = user_str [:-1]
            return_message = "2/1/" + user_str

        return return_message.encode('utf-8')

    def server_getmessage_encode(self, my_id, message): #메시지 보내기
        return_message = ""
        return_message += "3/" + my_id + "/" + message
        return return_message.encode('utf-8')
    
    def server_changepaswd_encode(self, message=""): #비밀번호 변경
        return_message = ""
        if message != "":
            return_message = "4/0/"+message
        else:
            return_message = "4/1"
        return return_message.encode('utf-8')
    
    def server_filesend_encode(self, target_id, file_name, file): #파일 전송
        basefile = base64.b64encode(file).decode('utf-8')
        return_message = "5/" + target_id +"/" + file_name + "/"+ str(len(basefile)) + "/" + basefile
        return return_message.encode('utf-8')

    def server_lib_encode(self, target_id, lib_file): #사서함 요청
        return_message = "6/" + target_id + "/" + lib_file
        return return_message.encode('utf-8')
    
    def server_fileget_encode(self, sender_id, file_name): #파일 왔음 전송
        return_message = "7/" + sender_id + "/" + file_name
        return return_message.encode('utf-8')


    def client_message_decode(self, message, client):
        """
        클라이언트 -> 서버 메시지
        회원가입 : [1/아이디/비밀번호/이름]
        로그인 : [2/아이디/비밀번호]
        메시지 전송 : [3/상대방 아이디/메시지]
        비밀번호 변경 : [4/새 비밀번호]
        파일 전송 : [5/상대방 아이디/파일명/파일사이즈/파일]
        사서함 요청 : [6/상대방 아이디]
        파일 요청 : [7/파일주인id/파일명]
        """
        message_str = message.decode('utf-8')
        #print(message_str[0], message_str[1],message_str[2],message_str[3])
        if client.file.file_wait == True:
            message_array = ["5", message_str]
        else:
            message_array = message_str.split("/")
            #print(message_array[0], message_array[1],message_array[2],message_array[3])

        
        
        return_data = {
            "is_ok" : True,
            "is_message" : True,
            "code" : 0,
            "message" : "",
            "data" : ""
        }

        if message_array[0] == "1":
            #print(message_array)
            data = self.process_obj.singup_obj.Singup(message_array[1], message_array[2], message_array[3])
            if data["is_ok"] == True:
                return_data["message"] = self.server_signup_encode()
            else:
                return_data["message"] = self.server_signup_encode(data["message"])
            return return_data
            
        elif message_array[0] == "2":
            data = self.process_obj.login_obj.is_login(message_array[1], message_array[2])
            if data["is_ok"] == True:
                client.is_login = True
                client.id = data["id"]

                self.process_obj.user_db.Login(client.id)
                user = self.process_obj.loaddata_obj.Get_dicdata(data["id"])
                return_data["message"] = self.server_login_encode(client.id, users = user)
            else:
                return_data["message"] = self.server_login_encode(client.id, message=data["message"])
            return return_data

        elif message_array[0] == "3":
            self.process_obj.user_db.Make_friend(client.id, message_array[1])
            self.process_obj.user_db.Set_new_message(client.id, message_array[1], message_array[2])

            return_data["is_message"] = False
            return_data["code"] = 3
            return_data["message"] = self.server_getmessage_encode(client.id, message_array[2]) #상대한테 보낼 메시지
            return_data["data"] = message_array[1] #상대 아이디
            return return_data
        elif message_array[0] == "4":

            temp_data = self.process_obj.singup_obj.Change_passwd(client.id, message_array[1])
            if temp_data["is_ok"] == True:
                return_data["message"] = self.server_changepaswd_encode()
            else:
                return_data["message"] = self.server_changepaswd_encode(temp_data["message"])
            return return_data
        elif message_array[0] == "5":
            if client.file.file_wait == False:
                client.file.file_wait = True
                client.file.target_id = message_array[1]
                client.file.file_name = message_array[2]
                client.file.file_size = int(message_array[3])
                file_data = message_str.split('/', 4)[4]

                #b_byte = base64.b64decode(message_array[4])
                #print("base64 사이즈:" , byte_len)
                if len(file_data) >= client.file.file_size:
                    #client.file.file = b_byte
                    self.process_obj.user_db.file_save(client.file.file_name, base64.b64decode(file_data), client.id)
                    
                    return_data["is_message"] = False
                    return_data["code"] = 3
                    return_data["data"] = client.file.target_id
                    return_data["message"] = self.server_fileget_encode(client.id, client.file.file_name)
                    self.process_obj.user_db.Set_new_file_message(client.id, client.file.target_id, client.file.file_name)
                    client.file.file_done()
                    
                    pass
                else:
                    client.file.file = file_data
                    return_data["is_message"] = False
                    return_data["code"] = 5
                pass
            else: #파일 계속 받기
                client.file.file += message_array[1]

                if client.file.file_size <= len(client.file.file): #파일이 다 받아짐
                    self.process_obj.user_db.file_save(client.file.file_name, base64.b64decode(client.file.file), client.id)
                    
                    return_data["is_message"] = False
                    return_data["code"] = 3
                    return_data["data"] = client.file.target_id
                    return_data["message"] = self.server_fileget_encode(client.id, client.file.file_name)
                    self.process_obj.user_db.Set_new_file_message(client.id, client.file.target_id, client.file.file_name)
                    client.file.file_done()
                    
                    pass
                else: #파일 다 못받음
                    return_data["is_message"] = False
                    return_data["code"] = 5

                    pass
            return return_data

        elif message_array[0] == "6":
            temp_text = self.process_obj.user_db.Get_doc_txt(client.id, message_array[1])
            self.process_obj.user_db.Change_read_count(client.id, message_array[1])
            return_data["message"] = self.server_lib_encode(message_array[1], temp_text)
            return return_data
        
        elif message_array[0] == "7":
            temp_f_id = message_array[1]
            temp_file_name = message_array[2]
            temp_file = self.process_obj.user_db.file_load(temp_file_name, temp_f_id)
            return_data["is_message"] = True
            #return_data["code"] = 3
            #return_data["data"] = client.id
            return_data["message"] = self.server_filesend_encode(temp_f_id, temp_file_name, temp_file)

            #self.server_filesend_encode(temp_f_id, client.file.file_name, base64.b64decode(client.file.file))

            return return_data

        pass

class ProcessClass():
    def __init__(self):
        self.singup_obj = singup_logic.SingupLogic()
        self.loaddata_obj = singup_logic.Load_data()
        self.login_obj = singup_logic.Login()
        self.user_db = user_logic.User_db()

        self.singup_obj.loaddata_obj = self.loaddata_obj
        self.login_obj.loaddata_obj = self.loaddata_obj

if __name__ == "__main__":
    import Server
    import socket
    cl = Server.ClientData(socket.socket())
    cl.id = "qwer1"
    me = MessageProtocol()
    st = me.client_message_decode("6/qwer".encode(), cl)
    print(st["message"].decode('utf8'))