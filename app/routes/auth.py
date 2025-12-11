from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from flasgger import swag_from
from app import db
from app.models.user import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
@swag_from({
    'tags': ['Autenticación'],
    'summary': 'Registrar nuevo usuario',
    'description': 'Crea un nuevo usuario en el sistema con username y password',
    'parameters': [
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'required': ['username', 'password'],
                'properties': {
                    'username': {
                        'type': 'string',
                        'example': 'usuario1',
                        'description': 'Nombre de usuario único'
                    },
                    'password': {
                        'type': 'string',
                        'example': 'contraseña123',
                        'description': 'Contraseña del usuario'
                    }
                }
            }
        }
    ],
    'responses': {
        201: {
            'description': 'Usuario creado exitosamente',
            'schema': {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string', 'example': 'Usuario creado exitosamente'},
                    'user': {
                        'type': 'object',
                        'properties': {
                            'id': {'type': 'integer', 'example': 1},
                            'username': {'type': 'string', 'example': 'usuario1'}
                        }
                    }
                }
            }
        },
        400: {
            'description': 'Datos faltantes o inválidos',
            'schema': {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string', 'example': 'Username y password son requeridos'}
                }
            }
        },
        409: {
            'description': 'El usuario ya existe',
            'schema': {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string', 'example': 'El usuario ya existe'}
                }
            }
        }
    }
})
def register():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username y password son requeridos'}), 400

    username = data['username']
    password = data['password']

    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'El usuario ya existe'}), 409

    user = User(username=username)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return jsonify({
        'message': 'Usuario creado exitosamente',
        'user': user.to_dict()
    }), 201

@auth_bp.route('/login', methods=['POST'])
@swag_from({
    'tags': ['Autenticación'],
    'summary': 'Iniciar sesión',
    'description': 'Autentica al usuario y retorna un JWT para acceder a rutas protegidas',
    'parameters': [
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'required': ['username', 'password'],
                'properties': {
                    'username': {
                        'type': 'string',
                        'example': 'usuario1',
                        'description': 'Nombre de usuario'
                    },
                    'password': {
                        'type': 'string',
                        'example': 'contraseña123',
                        'description': 'Contraseña del usuario'
                    }
                }
            }
        }
    ],
    'responses': {
        200: {
            'description': 'Login exitoso',
            'schema': {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string', 'example': 'Login exitoso'},
                    'access_token': {'type': 'string', 'example': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...'},
                    'user': {
                        'type': 'object',
                        'properties': {
                            'id': {'type': 'integer', 'example': 1},
                            'username': {'type': 'string', 'example': 'usuario1'}
                        }
                    }
                }
            }
        },
        400: {
            'description': 'Datos faltantes o inválidos',
            'schema': {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string', 'example': 'Username y password son requeridos'}
                }
            }
        },
        401: {
            'description': 'Credenciales inválidas',
            'schema': {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string', 'example': 'Credenciales inválidas'}
                }
            }
        }
    }
})
def login():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username y password son requeridos'}), 400

    username = data['username']
    password = data['password']

    user = User.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return jsonify({'error': 'Credenciales inválidas'}), 401

    access_token = create_access_token(identity=str(user.id))

    return jsonify({
        'message': 'Login exitoso',
        'access_token': access_token,
        'user': user.to_dict()
    }), 200
