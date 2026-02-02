import os

class User_db:
    def __init__(self):
        #self.my_id = id
        self.dir_path = "Data"
        self.user_dir_path = self.dir_path + "/" #변경됨
        pass

    def Login(self, id): #db 접속
        self.Make_doc(id)
        pass

    def Make_doc(self, id): #유저 폴더 생성

        if not os.path.exists(self.dir_path):
            os.mkdir(self.dir_path)
            pass
        if not os.path.exists(self.user_dir_path + id):
            os.mkdir(self.user_dir_path + id)
            pass

    def Make_friend(self, id, f_id): #친구 텍스트 생성
        if not os.path.exists(self.user_dir_path + id + "/" + f_id + ".txt"): #유저 -> 상대 텍스트
            with open(self.user_dir_path + id + "/" + f_id + ".txt", "w", encoding="utf-8") as f:
                f.write("0" + "\n")
            pass
        pass

        self.Make_doc(f_id) #상대 -> 유저 텍스트
        if not os.path.exists(self.user_dir_path + f_id + "/" + id + ".txt"):
            with open(self.user_dir_path + f_id + "/" + id + ".txt", "w", encoding="utf-8") as f:
                f.write("0" + "\n")
            pass
        pass

    def Get_read_line(self, id, f_id): #읽은 줄
        self.Make_friend(id, f_id)
        with open(self.user_dir_path + id + "/" + f_id + ".txt", "r", encoding="utf-8") as f:
            txt = f.read()
            temp = txt.splitlines()
            return int(temp[0])
        pass

    def Get_unread_line(self, id, f_id):
        read_line = self.Get_read_line(id, f_id)
        txt = self.Get_doc_txt_array(id, f_id)
        return len(txt) - read_line


    def Get_doc_txt(self, id, f_id): #채팅 가져오기 스트링
        temp_array = self.Get_doc_txt_array(id, f_id)
        txt = ""
        for i in temp_array:
            txt += i + "\n"
        return txt[:-1]

    def Get_doc_txt_array(self, id, f_id): #채팅 가져오기 읽은줄 없음
        self.Make_friend(id, f_id)
        with open(self.user_dir_path + id + "/" + f_id + ".txt", "r", encoding="utf-8") as f:
            txt = f.read()
            temp = txt.splitlines()
            return temp[1:]
        pass

    def Check_unread_status(self, id, f_id): #새로운 메세지 확인
        count = self.Get_read_line(id, f_id)
        if len(self.Get_doc_txt(id, f_id)) > count:
            return True
        else:
            return False
        
    def Set_new_message(self, id, f_id, message): #메세지 보내기 #변경됨
        data = {
            "is_ok" : True,
            "message" : "",
        }

        if not os.path.exists(self.user_dir_path + id + "/" + f_id + ".txt"):
            data["is_ok"] = False
            data["message"] = "유저의 상대 파일 존재하지 않음"
            return data

        with open(self.user_dir_path + id + "/" + f_id + ".txt", "a", encoding="utf-8") as f: #내 메세지 수정
            f.write("m,"+id +":"+message + "\n")
            pass

        if not os.path.exists(self.user_dir_path + f_id + "/" + id + ".txt"):
            data["is_ok"] = False
            data["message"] = "상대의 유저 파일 존재하지 않음"
            return data

        with open(self.user_dir_path + f_id + "/" + id + ".txt", "a", encoding="utf-8") as f: #상대 메시지 수정
            f.write("m,"+id + ":" + message + "\n")
        pass

        if data["is_ok"] == True:
            self.Change_read_count(id, f_id)
        return data
    
    def Set_new_file_message(self, id, f_id, file_name): #메세지 보내기 #변경됨
        data = {
            "is_ok" : True,
            "message" : "",
        }

        if not os.path.exists(self.user_dir_path + id + "/" + f_id + ".txt"):
            data["is_ok"] = False
            data["message"] = "유저의 상대 파일 존재하지 않음"
            return data

        with open(self.user_dir_path + id + "/" + f_id + ".txt", "a", encoding="utf-8") as f: #내 메세지 수정
            f.write("f,"+id +":"+file_name + "\n")
            pass

        if not os.path.exists(self.user_dir_path + f_id + "/" + id + ".txt"):
            data["is_ok"] = False
            data["message"] = "상대의 유저 파일 존재하지 않음"
            return data

        with open(self.user_dir_path + f_id + "/" + id + ".txt", "a", encoding="utf-8") as f: #상대 메시지 수정
            f.write("f,"+id + ":" + file_name + "\n")
        pass

        if data["is_ok"] == True:
            self.Change_read_count(id, f_id)
        return data

    def Change_read_count(self, id, f_id): #다 읽기
        txt = self.Get_doc_txt_array(id, f_id)
        new_txt = [str(len(txt))] + txt
        big_txt = ""
        for i in new_txt:
            big_txt = big_txt + i + "\n"
        
        with open(self.user_dir_path + id + "/" + f_id + ".txt", "w", encoding="utf-8") as f:
            f.write(big_txt)
        pass

    def file_save(self, name, file, id, f_id=None):

        with open(self.user_dir_path+id+"/"+name, "wb") as f:
            f.write(file)
            pass 
        
        pass

    def file_load(self, name, id):
        return_data = None
        with open(self.user_dir_path+id+"/"+name, "rb") as f:
            return_data = f.read()
        
        return return_data

if __name__ == "__main__":
    u = User_db()
    #u.Login("qwer")

    #u.Login("test1")
    #u.Login("test2")
    #u.Set_new_message("back", "qwer", "asdf")
    #print(u.Get_doc_txt_array("back", "qwer"))
    #print(u.Get_doc_txt("back", "qwer"))
    #u.Change_read_count("test1", "test2")

    """ u.Get_read_line("test1", "test2")
    u.Get_doc_txt("test1", "test2")
    u.Check_unread_status("test1", "test2")
    u.Set_new_message("test1", "test2", "asdf")
    u.Check_unread_status("test1", "test2") """

    #u.Login()
    #data = u.Set_new_message("taaa", "fds")
    #print(data["message"])