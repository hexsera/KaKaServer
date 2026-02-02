import os

class SingupLogic:
    def __init__(self):
        self.loaddata_obj = None
        self.full_singupdata = None
        self.pswd_uniq_s = ["!", "@", "#", "*", "$", "%"]


    def Singup(self, a_id, a_pswd, a_name):
        id = a_id
        pswd = a_pswd
        name = a_name

        self.full_singupdata = self.loaddata_obj.Get_data()


        full_message = ""
        id_message = ""
        pswd_message = ""
        name_message = ""

        check = True
        data = self.Id_check(id)
        if data["is_ok"] == False:
            id_message = data["message"]
            check = False

        data = self.Pswd_check(pswd)
        if data["is_ok"] == False:
            pswd_message = data["message"]
            check = False

        data = self.Name_check(name)
        if data["is_ok"] == False:
            name_message = data["message"]
            check = False
        

        if (check == True):
            self.loaddata_obj.Singup_save(id, pswd, name)
            
        else:
            if id_message != "":
                full_message += id_message

            if pswd_message != "":
                if full_message != "":
                    full_message += "\n"
                full_message += pswd_message

            if name_message != "":
                if full_message != "":
                    full_message += "\n"
                full_message += name_message
            pass



        data = {
                "is_ok": check,
                "id_message" : id_message,
                "pswd_message" : pswd_message,
                "name_message" : name_message,
                "message" : full_message
                }

        return data
    
    def Id_check(self, in_id):
        data = {
            "is_ok" : True,
            "message" : ""
        }
        for i in self.full_singupdata:
            #print(i)
            if (i[0] == in_id):
                data["message"] = "아이디가 중복되었습니다."
                data["is_ok"] = False
                #self.id_message = "아이디가 중복되었습니다."
                return data

        for i in in_id:
            if (i.encode().isalpha()):
                #print(i, "alp")
                pass
            elif (i.isdigit()):
                pass
            else:
                #self.id_message = "아이디는 영문과 숫자만 가능합니다."
                data["message"] = "아이디는 영문과 숫자만 가능합니다."
                data["is_ok"] = False
                return data
        
        return data

    def Pswd_check(self, in_pswd):
        data = {
            "is_ok" : True,
            "message" : ""
        }
        psd_num = False
        psd_eng = False
        psd_uniq = False
        for i in in_pswd:
            if (i.encode().isalpha()):
                #print(i, "alp")
                psd_eng = True
                pass
            elif (i.isdigit()):
                psd_num = True
                pass
            elif (i in self.pswd_uniq_s):
                psd_uniq = True
                pass
            else:
                #print(i, "alp")
                #self.pswd_message = "패스워드가 잘못되었습니다."
                data["is_ok"] = False
                return data
        
        if (psd_num == False):
            data["message"] = "패스워드에 번호가 포함되어있어야 합니다."
            data["is_ok"] = False
            return data
        elif (psd_eng == False):
            data["message"] = "패스워드에 영문이 포함되어있어야 합니다."
            data["is_ok"] = False
            return data
        elif (psd_uniq == False):
            data["message"] = "패스워드에 ! @ # * $ % 를 포함해야 합니다."
            data["is_ok"] = False
            return data
        else:
            pass

        return data
    
    def Name_check(self, in_name):
        data = {
            "is_ok" : True,
            "message" : ""
        }

        for i in self.full_singupdata:
            #print(i)
            if (i[2] == in_name):
                data["message"] = "닉네임이 중복되었습니다."
                data["is_ok"] = False
                return data
        return data

    def Change_passwd(self, id, pswd):
        data = {
            "is_ok" : True,
            "message" : ""
        }

        temp_data = self.Pswd_check(pswd)
        if temp_data["is_ok"] == False:
            data["is_ok"] = False
            data["message"] = temp_data["message"]
        else:
            temp_bool = self.loaddata_obj.Change_user_singup(id, c_pswd=pswd)
            if temp_bool == False:
                data["is_ok"] = False
                data["message"] = "아이디를 찾을 수 없습니다."
        return data



    
class Load_data():
    def __init__(self):
        self.singupdata = "loginData.txt"
        self.full_singupdata = [] #회원데이터 리스트
        self.dic_full_singupdata = []
        self.Singup_load()

        pass
    def Singup_save(self, id, pswd, name):
        if (self.Singup_data_check() == False):
            with open(self.singupdata, "w", encoding="utf-8") as f:
                f.write(id + "/" + pswd + "/" + name + "\n")
        else:
            self.full_singupdata.append([id, pswd, name])
            self.Singupdata_new_save()
        
        self.Singup_load()
        pass
    
    def Singupdata_new_save(self):
        save_str = ""
        for i in self.full_singupdata:
            save_str += f"{i[0]}/{i[1]}/{i[2]}\n"
            pass

        with open(self.singupdata, "w", encoding="utf-8") as f:
            f.write(save_str)
            pass
        self.Singup_load()

    def Change_user_singup(self, id, c_id = None, c_pswd = None, c_name = None):
        for i in self.full_singupdata:
            if i[0] == id:
                if c_id != None:
                    i[0] = c_id
                
                if c_pswd != None:
                    i[1] = c_pswd

                if c_name != None:
                    i[2] = c_name
                self.Singupdata_new_save()
                return True
        return False

    def Get_name_to_id(self, name):
        for i in self.full_singupdata:
            if i[2] == name:
                return i[0]

    def Singup_load(self): #파일 읽기
        if (self.Singup_data_check() == False):
            return False

        with open(self.singupdata, "r", encoding="utf-8") as f:
            txt = f.read()
            redata = []

            temp = txt.splitlines()
            for i in temp:
                if i != "":
                    redata.append(i.split("/"))
                else:
                    pass

            self.full_singupdata = redata
            self.Singup_to_dic()
        return True
    
    def Singup_to_dic(self):
        dic_data = []
        if (len(self.full_singupdata) != 0):
            for i in self.full_singupdata:
                temp_dic = {
                    "id" : i[0],
                    "pw" : i[1],
                    "name": i[2]
                }
                dic_data.append(temp_dic)
        self.dic_full_singupdata = dic_data

    def Singup_data_check(self):
        if (os.path.exists(self.singupdata)):
            return True
        else:
            return False
        pass
        
    def Get_data(self):
        #data = self.Singup_load()
        return self.full_singupdata

        
    def Get_dicdata(self, filter_id=None):
        return_dic = []
        if filter_id != None:
            for i in self.dic_full_singupdata:
                if i["id"] != filter_id:
                    return_dic.append(i)
                else:
                    pass
        return return_dic



class Login():
    def __init__(self):
        self.loaddata_obj = None
        self.full_singupdata = []
        pass

    def Login_check(self, id, pswd):
        data = {
            "is_ok" : False,
            "name" : "",
            "message": ""
        }

        self.full_singupdata = self.loaddata_obj.Get_data()

        for i in self.full_singupdata:
            if (i[0].strip() == id.strip()):
                if (i[1].strip() == pswd.strip()):
                    data["is_ok"] = True
                    data["name"] = i[2]
                    return data
                else:
                    data["message"] = "패스워드가 틀렸습니다."
                    return data
            
        data["message"] = "아이디가 없습니다."
        return data

    def is_login(self, id, pswd):
        check_data = self.Login_check(id, pswd)

        data = {
            "is_ok" : False,
            "id" : "",
            "pswd" : "",
            "name" : "",
            "message" : ""
        }
        if (check_data["is_ok"] == True):
            data["is_ok"] = True
            data["id"] = id
            data["pswd"] = pswd
            data["name"] = check_data["name"]
            data["message"] = ""
            pass
        else:
            data["is_ok"] = False
            data["message"] = check_data["message"]
            pass

        return data
    pass


if __name__ == "__main__":
    test = Load_data()
    dt = test.Get_dicdata("qwer")
    print("dic: ", dt)
    print("load2")
    dt = test.Get_dicdata("qwer1")
    print("dic: ", dt)

    """ test = SingupLogic()
    test.loaddata_obj = Load_data()

    print(test.Singup("gerg", "gdfg23123!", "gerg")) """

    """ test = Login()
    test.loaddata_obj = Load_data()
    data = test.is_login("back", "bacsk")
    print(data["is_ok"]) """