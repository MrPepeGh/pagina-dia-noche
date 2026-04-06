# soap_server.py

from spyne import Application, rpc, ServiceBase, Integer, Unicode
from spyne import Iterable
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication
from wsgiref.simple_server import make_server

# =========================
# CORS Middleware
# =========================
class CORSMiddleware:
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        def cors_start_response(status, headers, exc_info=None):
            headers.append(('Access-Control-Allow-Origin', '*'))
            headers.append(('Access-Control-Allow-Methods', 'GET, POST, OPTIONS'))
            headers.append(('Access-Control-Allow-Headers', 'Content-Type, SOAPAction'))
            return start_response(status, headers, exc_info)

        if environ['REQUEST_METHOD'] == 'OPTIONS':
            start_response('200 OK', [
                ('Access-Control-Allow-Origin', '*'),
                ('Access-Control-Allow-Methods', 'GET, POST, OPTIONS'),
                ('Access-Control-Allow-Headers', 'Content-Type, SOAPAction'),
                ('Content-Length', '0')
            ])
            return [b'']

        return self.app(environ, cors_start_response)

# =========================
# "Base de datos"
# =========================
mesas_db = {}
productos_db = {}

next_mesa_id = 1
next_producto_id = 1

# =========================
# SERVICIO SOAP
# =========================
class RestaurantService(ServiceBase):

    # ========= MESAS =========
    @rpc(Unicode, _returns=Unicode)
    def create_mesa(ctx, nombre):
        global next_mesa_id
        mesas_db[next_mesa_id] = {
            "id": next_mesa_id,
            "nombre": nombre
        }
        result = f"{next_mesa_id}|{nombre}"
        next_mesa_id += 1
        return result

    @rpc(_returns=Iterable(Unicode))
    def list_mesas(ctx):
        for m in mesas_db.values():
            yield f"{m['id']}|{m['nombre']}"

    @rpc(Integer, Unicode, _returns=Unicode)
    def update_mesa(ctx, mesa_id, nombre):
        if mesa_id in mesas_db:
            mesas_db[mesa_id]["nombre"] = nombre
            return f"{mesa_id}|{nombre}"
        return "ERROR|No existe"

    @rpc(Integer, _returns=Unicode)
    def delete_mesa(ctx, mesa_id):
        if mesa_id in mesas_db:
            del mesas_db[mesa_id]
            return "OK|Eliminada"
        return "ERROR|No existe"

    # ========= PRODUCTOS =========
    @rpc(Unicode, Integer, _returns=Unicode)
    def create_producto(ctx, nombre, precio):
        global next_producto_id
        productos_db[next_producto_id] = {
            "id": next_producto_id,
            "nombre": nombre,
            "precio": precio
        }
        result = f"{next_producto_id}|{nombre}|{precio}"
        next_producto_id += 1
        return result

    @rpc(_returns=Iterable(Unicode))
    def list_productos(ctx):
        for p in productos_db.values():
            yield f"{p['id']}|{p['nombre']}|{p['precio']}"

    @rpc(Integer, Unicode, Integer, _returns=Unicode)
    def update_producto(ctx, producto_id, nombre, precio):
        if producto_id in productos_db:
            productos_db[producto_id]["nombre"] = nombre
            productos_db[producto_id]["precio"] = precio
            return f"{producto_id}|{nombre}|{precio}"
        return "ERROR|No existe"

    @rpc(Integer, _returns=Unicode)
    def delete_producto(ctx, producto_id):
        if producto_id in productos_db:
            del productos_db[producto_id]
            return "OK|Eliminado"
        return "ERROR|No existe"


# =========================
# CONFIGURACIÓN SOAP
# =========================
application = Application(
    [RestaurantService],
    tns='restaurant.soap',
    in_protocol=Soap11(validator='lxml'),
    out_protocol=Soap11()
)

app_with_cors = CORSMiddleware(WsgiApplication(application))

# =========================
# RUN SERVER
# =========================
if __name__ == '__main__':
    server = make_server('0.0.0.0', 3004, app_with_cors)

    print("="*50)
    print("Servidor SOAP - RESTAURANTE")
    print("="*50)
    print("Endpoint: http://localhost:3004")
    print("WSDL: http://localhost:3004/?wsdl")
    print("="*50)
    print("MESAS:")
    print("  create_mesa(nombre)")
    print("  list_mesas()")
    print("  update_mesa(id, nombre)")
    print("  delete_mesa(id)")
    print("="*50)
    print("PRODUCTOS:")
    print("  create_producto(nombre, precio)")
    print("  list_productos()")
    print("  update_producto(id, nombre, precio)")
    print("  delete_producto(id)")
    print("="*50)

    server.serve_forever()