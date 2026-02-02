from socket import *
from threading import *
import queue
import Message_protocol

class KaKaServer:
    def __init__(self):

        self.clients = []
        self.message_queue = queue.Queue()
        self.sock = socket(AF_INET, SOCK_STREAM)
        self.ip = ''
        self.port = 2500
        self.sock.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
        self.sock.bind((self.ip, self.port))
        print("서버 준비 완료")
        self.sock.listen(100)
        cth_acc = Thread(target=self.accept_thread)
        cth_acc.daemon = True
        cth_acc.start()
        self.main()

    def accept_thread(self):
        while True:
            c_socket, (ip, port) = self.sock.accept()

            is_exist = False
            for i in self.clients:
                if i.sock == c_socket:
                    is_exist = True
                    break

            if is_exist == True:
                continue
            
            client_data = ClientData(c_socket)
            self.clients.append(client_data)

            print(ip, ':', str(port), ' 가 연결되었습니다')
            cth = Thread(target=self.receive_thread, args=(client_data,))
            cth.daemon = True
            cth.start()

    def receive_thread(self, c_data):
        while True:
            try:
                meassage = c_data.sock.recv(4096)
                if not meassage:
                    break
            except ConnectionResetError:
                print("연결 강제 끊김")
                break

            except Exception as e:
                print("receive", e)
                continue
            else:
                print("받은 메시지: ", meassage.decode('utf-8')[:30])
                self.message_queue.put([c_data, meassage])

                
        self.clients.remove(c_data)
        c_data.sock.close()

    def send_str_message(self, c_data, message):
        print("메시지 전달")
        print(message.decode('utf-8')[:30])
        try:
            c_data.sock.sendall(message)
        except Exception as e:
            print("send 오류: ", e)
            return False
        return True
    
    def main(self):
        print("main 가동")
        mp_obj = Message_protocol.MessageProtocol()
        while True:
            if self.message_queue.empty() == False:
                q = self.message_queue.get()
                data = mp_obj.client_message_decode(q[1], q[0])
                #print(data)
                if data["is_ok"] == True:
                    if data["is_message"] == True:
                        if self.send_str_message(q[0], data["message"]) == False:
                            print("메세지 전달 오류")
                    else:
                        if data["code"] == 3: #상대를 찾아 메시지 보내기
                            temp_client = self.findOnlineClient(data["data"])
                            if temp_client != None:
                                self.send_str_message(temp_client, data["message"])

                            pass
                        elif data["code"] == 5: #파일전송 루프 메시지
                            pass

    def findOnlineClient(self, id):
        print("찾는 유저: ", id)
        for i in self.clients:
            if i.id == id:
                return i
        print("찾는 클라이언트가 온라인이 아닙니다.")
        return None
    
class ClientData():
    def __init__(self, sock):
        self.is_login = False
        self.id = ""
        self.name = ""
        self.sock = sock
        self.file = File_wait()

class File_wait():
    def __init__(self):
        self.file_wait = False
        self.target_id = None
        self.file_name = None
        self.file_size = None
        self.file = None

    def file_done(self):
        self.file_wait = False
        self.target_id = None
        self.file_name = None
        self.file_size = None
        self.file = None




if __name__ == "__main__":
    KaKaServer()