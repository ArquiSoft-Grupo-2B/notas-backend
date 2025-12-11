from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from app import db
from app.models.note import Note

notes_bp = Blueprint('notes', __name__)

@notes_bp.route('', methods=['POST'])
@jwt_required()
@swag_from({
    'tags': ['Notas'],
    'summary': 'Crear una nueva nota',
    'description': 'Crea una nueva nota para el usuario autenticado. Requiere token JWT.',
    'security': [{'Bearer': []}],
    'parameters': [
        {
            'name': 'Authorization',
            'in': 'header',
            'type': 'string',
            'required': True,
            'description': 'JWT Token. Formato: Bearer <token>'
        },
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'required': ['content'],
                'properties': {
                    'content': {
                        'type': 'string',
                        'example': 'Esta es mi primera nota',
                        'description': 'Contenido de la nota'
                    }
                }
            }
        }
    ],
    'responses': {
        201: {
            'description': 'Nota creada exitosamente',
            'schema': {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string', 'example': 'Nota creada exitosamente'},
                    'note': {
                        'type': 'object',
                        'properties': {
                            'id': {'type': 'integer', 'example': 1},
                            'user_id': {'type': 'integer', 'example': 1},
                            'content': {'type': 'string', 'example': 'Esta es mi primera nota'},
                            'created_at': {'type': 'string', 'example': '2025-12-11T10:30:00'}
                        }
                    }
                }
            }
        },
        400: {
            'description': 'Contenido faltante',
            'schema': {
                'type': 'object',
                'properties': {
                    'error': {'type': 'string', 'example': 'El contenido es requerido'}
                }
            }
        },
        401: {
            'description': 'Token inválido o faltante',
            'schema': {
                'type': 'object',
                'properties': {
                    'msg': {'type': 'string', 'example': 'Missing Authorization Header'}
                }
            }
        }
    }
})
def create_note():
    data = request.get_json()

    if not data or not data.get('content'):
        return jsonify({'error': 'El contenido es requerido'}), 400

    user_id = get_jwt_identity()
    content = data['content']

    note = Note(user_id=user_id, content=content)

    db.session.add(note)
    db.session.commit()

    return jsonify({
        'message': 'Nota creada exitosamente',
        'note': note.to_dict()
    }), 201

@notes_bp.route('', methods=['GET'])
@jwt_required()
@swag_from({
    'tags': ['Notas'],
    'summary': 'Obtener todas las notas del usuario',
    'description': 'Retorna todas las notas del usuario autenticado ordenadas por fecha de creación (más recientes primero). Requiere token JWT.',
    'security': [{'Bearer': []}],
    'parameters': [
        {
            'name': 'Authorization',
            'in': 'header',
            'type': 'string',
            'required': True,
            'description': 'JWT Token. Formato: Bearer <token>'
        }
    ],
    'responses': {
        200: {
            'description': 'Lista de notas del usuario',
            'schema': {
                'type': 'object',
                'properties': {
                    'notes': {
                        'type': 'array',
                        'items': {
                            'type': 'object',
                            'properties': {
                                'id': {'type': 'integer', 'example': 1},
                                'user_id': {'type': 'integer', 'example': 1},
                                'content': {'type': 'string', 'example': 'Mi nota'},
                                'created_at': {'type': 'string', 'example': '2025-12-11T10:30:00'}
                            }
                        }
                    }
                }
            }
        },
        401: {
            'description': 'Token inválido o faltante',
            'schema': {
                'type': 'object',
                'properties': {
                    'msg': {'type': 'string', 'example': 'Missing Authorization Header'}
                }
            }
        }
    }
})
def get_notes():
    user_id = get_jwt_identity()

    notes = Note.query.filter_by(user_id=user_id).order_by(Note.created_at.desc()).all()

    return jsonify({
        'notes': [note.to_dict() for note in notes]
    }), 200
