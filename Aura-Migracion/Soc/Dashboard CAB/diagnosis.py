diagnostico = {
    'Cobertura': ['Acorde con nuestros estudios, NO es posible garantizar cobertura en el lugar que especifica el \
cliente ya que pueden existir problemas en la comunicación de voz y datos por la falta de señal recibida \
y/o enviada por el teléfono debido a la distancia entre el móvil y la Estación Base que le brinda servicio.',
                  1],
    'Obstrucción': ['Acorde con nuestros estudios, para este caso en particular, NO es posible garantizar buena \
cobertura en el lugar donde se encuentra el cliente ya que pueden existir problemas en la comunicación de \
voz y datos por la pérdida de señal recibida y/o enviada por el teléfono debido a las obstrucciones \
topográficas entre el móvil y la Estación Base que le brinda servicio.', 1],
    'Pérdida Interiores': ['Acorde con nuestros estudios, para este caso en particular, NO es posible garantizar \
buena cobertura en el lugar donde se encuentra el cliente ya que pueden existir problemas en la comunicación \
de voz y datos por la pérdida de señal recibida y/o enviada por el teléfono debido a las pérdidas de \
penetración en interiores.', 1],
    'Percepción': ['Cliente presenta baja percepción del servicio de datos sobre la red 3G ofrecida en la zona por \
Movistar en comparación al servicio 4G de la competencia', 1],
    'Pisos Altos': ['Acorde con nuestros estudios, para este caso en particular, NO es posible garantizar buen \
servicio en el lugar donde se encuentra el cliente ya que pueden existir problemas en la comunicación de voz y \
datos por la interferencia que se presenta en los pisos altos debida a la variedad de señal recibida de muchas \
Estaciones Base.', 1],
    'Capacidad': ['Acorde con nuestros estudios, para este caso en particular, NO es posible garantizar buen servicio \
en el lugar donde se encuentra el cliente ya que pueden existir problemas en la comunicación de voz y datos \
por la gran demanda de recursos sobre la Estación Base debida al alto tráfico y número de usuarios.', 1],
    'Tecnología Inapropiada': ['El cliente cuenta con un terminal que opera en la red 2G y 3G y por estrategia de la \
compañía en la zona no se cuenta con dicha tecnología.', 2],
    'Energía y Robos': ['Desafortunadamente estamos teniendo problemas externos a nuestra operación dado que se \
presentan robos y cortes de energía que afecta el normal funcionamiento de la estación celular que brinda \
cobertura al lugar donde se encuentra el cliente.', 3],
    'Mala Configuración': ['Acorde con nuestras validaciones, el cliente podría tener problemas por \
desaprovisionamiento , tener mal configurado su terminal o este estar presentado fallas de HW.', 4],
    'Externas de Red': ['Estamos teniendo problemas externos a nuestra operación que impiden efectuar labores de \
mantenimiento y por ende se impacta el servicio en la zona donde se encuentra el cliente.', 5],
    'Interferencia': ['Estamos teniendo problemas externos a nuestra operación dado que la Estación Base que provee \
señal en la zona está siendo interferida por un particular afectando las comunicaciones de voz y datos.', 5],
    'Fallas de Red': ['Estamos teniendo problemas con el servicio en el lugar donde se encuentra el cliente debidos a \
fallas en uno de nuestros elementos de red.', 6],
    'Optimización': ['', 7],
    'Información Incompleta': ['La información suministrada en el caso está incompleta o no es suficiente para \
realizar un análisis confiable.', 8],
    'No hay registros en la red': ['Acorde con nuestras validación, la línea no presenta eventos de Red, esto podría \
ser por una incorrecta configuración de su terminal, estar presentando fallas de hardware o tener el equipo apagado, \
por lo que en este sentido no contamos con información para analizar el caso.', 9],
    'Otra solución': ['', 10]
}

solucion = {
    1: {
        'No Aprobada': "De momento no se tienen presupuestados despliegues en la zona, el área comercial deberá \
gestionar el Capex y Opex para la implementación de una solución con las siguientes características:",
        'Aprobada': 'La compañía tiene presupuestado el despliegue en la zona de una solución que posiblemente dará \
solución al cliente. Esta implementación tiene pendiente su cronograma de ejecución.'
    },
    2: 'Se sugiere buscar con el cliente las alternativas para efectuar cambio de equipo que soporte 4G VoLTE ya que \
en esta podrá contar con un mejor servicio en términos de calidad y cobertura.',
    3: 'Lamentablemente las situaciones de orden público y la estabilidad de red eléctrica comercial se salen de \
nuestras manos, no obstante, durante los eventos de falla se instala una planta eléctrica provisional en el \
menor tiempo posible con el fin de habilitar la señal celular en la zona.',
    4: 'Se sugiere que este caso sea gestionado por la mesa de servicio donde puedan validar configuraciones y \
funcionamiento del terminal. Se procede con el cierre del caso.',
    5: 'Nos encontramos trabajando arduamente en conjunto con las autoridades competentes para una pronta solución que \
permita garantizar nuevamente el servicio. Estimamos un tiempo de 30 días para dar solución.',
    6: 'Nos encontramos trabajando arduamente en una pronta solución que permita garantizar nuevamente el servicio. \
Estimamos dar solución en un periodo de 8 horas.',
    7: 'Afortunadamente fue posible realizar labores de optimización en la estación, logrando mejoras en el servicio. \
Las pruebas son exitosas tanto para voz como para datos. Por lo \
mencionado anteriormente, se indica que con la infraestructura de red actual se garantiza cobertura en el \
lugar donde se encuentra el cliente.',
    8: 'Dado que no se cuenta con la información suficiente, se procede con el cierre del caso.',
    9: 'Se sugiere que este caso sea gestionado por la mesa de servicio donde puedan validar configuraciones y \
funcionamiento del terminal. Se procede con el cierre del caso.',
    10: ''
}
