# Pantalla de autenticación (Login)

## Índice

- [Pantalla de autenticación (Login)](#pantalla-de-autenticación)
  - [Índice](#índice)
  - [1. Descripción](#1-descripción)
  - [2. Información de los servicios consumidos en la pantalla](#2-información-de-los-servicios-consumidos-en-la-pantalla)
    - [Captcha](#captcha)
    - [Formulario de Login](#login)

---

## 1. Descripción

La pantalla de autenticación (/login) es la encargada de manejar las peticiones que se realizan hacia el Backend, donde se ingresa como campos principales el usuario de telefónica, la clave registrada del directorio activo y un código captcha que proviene de otro servicio consumido por el Frontend, en este apartado se consumen dos endpoints que se explicaran a detalle mas adelante, su principal funcionalidad es permitir o denegar el acceso hacia los dashboard del portal DYT, en el caso de que el usuario realice un Login satisfactorio se le llevara a la ruta principal (/dashboard) donde tendrá acceso a una pantalla especifica dependiendo del rol que exponga el JWT generado por el servicio de autenticación. En dado caso de que el Login sea denegado, se le mostrara una alerta al usuario y un mensaje de error dependiendo del código retornado por el servicio de Backend.

[Volver al Índice](#índice)

---

## 2. Información de los servicios consumidos en la pantalla

## Captcha

![Login](img/captcha.png)

Este servicio es el encargado de generar el código de seguridad que se muestra en la parte superior para evitar que programas automatizados (bots) realicen peticiones en línea o creación de spam. Al ser consumido se expone un JSON con un valor en formato base64 que luego es traducido a una imagen desde el cliente.

|          Servicio           | Descripción                       |
| :-------------------------: | :-------------------------------- |
|        **Iniciador**        | Consumidor interno                |
| **Método de transferencia** | REST                              |
|        **Sintaxis**         | JSON                              |
|       **Método HTTP**       | POST                              |
|        **Path API**         | **_/PROXY_AMBIENTE_URL/captcha_** |

## Respuesta exitosa generada por el servicio

```json
{
  "error": 0,
  "message": "Exito",
  "values": {
    "space": "dERZpWrSrIndwgD6+yVl3Q==",
    "Image": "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"
  }
}
```

[Volver al Índice](#índice)

## Formulario de Login

![Login](img/loginForm.png)

El consumo de este servicio da por respuesta el token que contiene la información del usuario, la cual posteriormente se desencripta y se guarda la data en un estado global para ser usada en el dashboard principal.

|          Servicio           | Descripción                     |
| :-------------------------: | :------------------------------ |
|        **Iniciador**        | Consumidor interno              |
| **Método de transferencia** | REST                            |
|        **Sintaxis**         | JSON                            |
|       **Método HTTP**       | POST                            |
|        **Path API**         | **_/PROXY_AMBIENTE_URL/login_** |

### Respuesta exitosa generada por el servicio

```json
{
  "token": "eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJhcG1vbnJveXBlIiwib3BlcmF0aW9ucyI6eyJpZCI6MCwicm9sZSI6IlJPTEVfQ0xPVUQiLCJjcmVhdGVFc3RpbWF0ZSI6ZmFsc2UsInVwZGF0ZUVzdGltYXRlIjpmYWxzZSwiZGVsZXRlRXN0aW1hdGUiOmZhbHNlLCJ2aWV3RXN0aW1hdGUiOnRydWV9LCJpc3MiOiJzZWxmIiwiZXhwIjoxNjk4MzM1MjM1LCJpYXQiOjE2OTgzMzE2MzUsImVtYWlsIjoiQVBNT05ST1lQRUBuaC5pbmV0In0.v7T80F2J_rp89U_sSV00Mu3gqciDRCbx92Rnt2AmnApo9a6J_cAc2h0j4aKt10JvwIfpmOexk8cjvgQRZWh0lDfbXzYykyUjfbi7jqrPNpLlCOacJp1p3MxIIQHlcNQmNRe7yXMkxRVxmejEn_v44PNkwIzLaz9fFcRjqnkVHRzwxm7f1LwEsWeg92v3J98Ofk14S7PRutUZiSss8qpC7apGDttN_l73FLDBTSR3oprQbd6TbFsm6xhB35PNLq8IeiXxTuJZTveFROWGBPtI9Zzc2f0cg7kMlEakJIxwZ-BFvfWLTcb4HX7iRVVjZsQjK8x_kRNUEGphWOyMm2rOSg"
}
```

### Campos enviados por el cliente

| Field Name |      Description      |  Type  | Required? |
| :--------: | :-------------------: | :----: | :-------: |
|  username  |   Nombre de usuario   | String |     Y     |
|  password  | Contraseña de usuario | String |     Y     |
|    code    | Imagen código captcha | String |     Y     |

### Códigos de estado manejados en el lado del cliente

| Código |             Mensaje             |
| :----: | :-----------------------------: |
|  404   |        Usuario no existe        |
|  403   |     Credenciales invalidas      |
|  412   |        Captcha inválido         |
|  400   | 400: Error al obtener los datos |

[Volver al Índice](#índice)
