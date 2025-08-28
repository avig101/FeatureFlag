from flask import Flask
import redis
import time
import os
from splitio import get_factory
from splitio.exceptions import TimeoutException


app = Flask(__name__)

# --- Configuración de Split.io ---
factory = get_factory('jjou13primeh76diu03jncl2sru1a1l7scdi')
try:
    factory.block_until_ready(5)
except TimeoutException:
    # The SDK failed to initialize in 5 seconds. Abort!
    sys.exit()

split = factory.client()

def wait_for_redis():
    """Esperar a que Redis esté disponible"""
    max_retries = 10
    retry_delay = 1
    
    for i in range(max_retries):
        try:
            redis_client = redis.Redis(host='localhost', port=6379, db=0)
            redis_client.ping()
            print("✅ Redis conectado exitosamente")
            return redis_client
        except redis.ConnectionError:
            print(f"⏳ Esperando por Redis... ({i+1}/{max_retries})")
            time.sleep(retry_delay)
    
    raise Exception("❌ No se pudo conectar a Redis")

@app.route('/')
def contador_visitas():
    try:
        redis_client = wait_for_redis()
        visitas = redis_client.incr('visitas')

        # Evaluar flag en Split.io
        treatment = split.get_treatment('CUSTOMER_ID', 'myflag')

        # Lógica por defecto: verde impar, rojo par
        if visitas % 2 == 0:
            color = "red"
        else:
            color = "green"

        # Si el feature flag en Split.io está activado, aplicar override
        if treatment == "on":
            # Mantenemos la lógica par/rojo, impar/verde
            bg_color = color
        else:
            # Si el flag está "off", siempre verde (ejemplo)
            bg_color = "white"

        return f'''
        <html>
            <body style="font-family: Arial; text-align: center; padding: 50px; background-color:{bg_color};">
                <h1>📊 Contador de Visitas</h1>
                <p style="font-size: 24px;">¡Número de visitas: <strong>{visitas}</strong>! 🎉</p>
                <p>✅ Redis funcionando correctamente</p>
                <p>🎛 Feature flag: {treatment}</p>
                <a href="/reiniciar">🔄 Reiniciar contador</a> | 
                <a href="/health">❤️ Health check</a>
            </body>
        </html>
        '''
    except Exception as e:
        return f'❌ Error: {str(e)}'

@app.route('/reiniciar')
def reiniciar_contador():
    try:
        redis_client = wait_for_redis()
        redis_client.set('visitas', 0)
        return '✅ ¡Contador reiniciado! <a href="/">Volver</a>'
    except Exception as e:
        return f'❌ Error: {str(e)}'

@app.route('/health')
def health_check():
    try:
        redis_client = wait_for_redis()
        redis_client.ping()
        return '✅ Health check: Todo funciona correctamente (Flask + Redis)'
    except Exception as e:
        return f'❌ Health check failed: {str(e)}'

if __name__ == '__main__':
    print("🚀 Iniciando aplicación Flask + Redis + Split.io...")
    app.run(host='0.0.0.0', port=5000)
