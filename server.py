from http.server import HTTPServer
from handlers import HttpHandler


HOST = "0.0.0.0"
PORT = 3000


def run():
    server_address = (HOST, PORT)
    http = HTTPServer(server_address, HttpHandler)
    print(f"Server started at http://localhost:{PORT}")
    try:
        http.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped")
        http.server_close()


if __name__ == "__main__":
    run()
