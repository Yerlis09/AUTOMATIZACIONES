# Dashboard Designer

## Índice

- [Dashboard Designer](#pantalla-de-designer)
  - [Índice](#índice)
  - [1. Descripción](#1-descripción)
  - [2. Flujo de Dashboard](#2-flujo-de-dashboard)
    - [Formulario de información de usuario](#1-formulario-de-información-de-usuario)
    - [Categorias y recursos](#2-categorias-y-recursos)
    - [Estimados](#3-estimados)
    - [Edición y Eliminación](#4-edición-y-eliminación)
    - [Células y Trenes](#5-células-y-trenes)

---

## 1. Descripción

![Dashboard Design](img/dashboardDesign.png)

Esta pantalla solo está disponible para los usuarios con role (ROLE_DESIGN), es la encargada de la gestión de las DYT, donde el usuario Arquitecto puede realizar la creación, lectura, actualización y eliminación de la información, estos elementos se cubrirán más a detalle en los siguientes ítems.

[Volver al Índice](#índice)

---

## 2. Flujo de Dashboard

Este apartado del dashboard consta de múltiples componentes, por lo cual se explicara uno por uno junto con los respectivos servicios que consume y los datos necesarios para su correcto funcionamiento.

### 1. Formulario de información de usuario

La información detallada sobre los parámetros que recibe este formulario se puede encontrar en la tabla posterior, todos los campos son necesario y serán almacenados en el cuerpo del estimado. El usuario Arquitecto a partir de este componente puede crear un proyecto nuevo haciendo click en el botón **Crear** lo cual desplegara un campo de formulario de tipo **Input**, por otro lado, si quiere acceder a un estimado creado con anterioridad, debe dar click en el botón **Seleccionar** y luego escoger la célula a la que pertenece el proyecto, haciendo eso, el campo de tipo Select se llenara con los datos presentados por el Backend.

![User Form](img/userForm.png)

| Field Name  |              Description              |  Type  | Required? |
| :---------: | :-----------------------------------: | :----: | :-------: |
|   trainId   |              ID Del tren              | String |     Y     |
|   cellId    | ID De la célula perteneciente al tren | String |     Y     |
| projectName |          Nombre del proyecto          | String |     Y     |
|  userName   |        Nombre de usuario (PO)         | String |     Y     |
|    email    |        Correo de usuario (PO)         | String |     Y     |
|  linkGLPI   |               Link GLPI               | String |     Y     |

#### - Servicios consumidos por el cliente en el formulario de información de usuario

|                             Path API                             |                                        Description                                         | Método de transferencia | Método HTTP |
| :--------------------------------------------------------------: | :----------------------------------------------------------------------------------------: | :---------------------: | :---------: |
|           **_/PROXY_AMBIENTE_URL/listTeams/allCells_**           |      Servicio encargado de traer todas las células junto con el tren al que pertenece      |          REST           |    POST     |
|       **_/PROXY_AMBIENTE_URL/listTeams/projectsByCells_**        |    Servicio encargado de obtener los proyectos pertenecientes a la células seleccionada    |          REST           |    POST     |
| **_/PROXY_AMBIENTE_URL/listTeams/getEstimatesByProjectAndCell_** | Servicio encargado de obtener los estimados en base a la célula y el proyecto seleccionado |          REST           |    POST     |

Este último servicio **getEstimatesByProjectAndCell** solo es consumido si el usuario Arquitecto desea consultar los estimados que pertenecen al proyecto seleccionado, para esto el campo debe estar habilitado para hacer la respectiva selección, en caso contrario, el estado de creación estaría activo y no se llamaría el endpoint mencionado anteriormente, en caso de que se haga la selección se le llevara a la pestaña de Estimado y se le mostrara los estimados creados pertenecientes al proyecto.

![Estimates](img/estimados.png)

[Volver al Índice](#índice)

### 2. Categorias y recursos

Este componente expone la información suministrada por el Backend sobre las categorías y recursos que se encuentran almacenados en la base de datos, aquí el arquitecto puede navegar entre las diferentes categorías que se encuentran en el apartado izquierdo de la imagen, por otro lado, puede seleccionar el recurso que desea añadir a la cotización, al hacer click en el ítem, este procede a añadirse a la caja de [estimados](#3-estimados) que se presentan en la parte inferior del dashboard.

![Categories And Resources](img/categoriesAndResources.png)

### Servicios consumidos por las categorías y recursos

|                             Path API                              |                                  Description                                  | Método de transferencia | Método HTTP |
| :---------------------------------------------------------------: | :---------------------------------------------------------------------------: | :---------------------: | :---------: |
| **_/PROXY_AMBIENTE_URL/listTeams/resourceTypeList/{idCategory}_** | Servicio encargado de traer todos los recursos pertenecientes a una categoría |          REST           |    POST     |
|         **_/PROXY_AMBIENTE_URL/listTeams/categoryList_**          |              Servicio encargado de obtener todas las categorías               |          REST           |    POST     |

[Volver al Índice](#índice)

### 3. Estimados

Al realizar la selección de uno o varios recursos mostrados anteriormente, el cliente (Navegador) procede a agregarlos en la parte inferior de la pantalla como se muestra en la siguiente imagen, donde se ingreso como ejemplo un recurso **Virtual Machine Azure**

![Estimate Example](img/estimateEx.png)

Este componente es el encargado de la creación del estimado, es aquí donde el usuario Arquitecto debe proveer toda la información necesaria para obtener los costos en base las configuraciones deseadas, a continuación se muestra una tabla de los elementos que se deben ingresar.

|   Field Name   |                                         Description                                          |  Type  | Required? |
| :------------: | :------------------------------------------------------------------------------------------: | :----: | :-------: |
|      name      |                                     Nombre del estimado                                      | String |     Y     |
|  environment   |                          Ambiente donde será desplegado el recurso                           | String |     Y     |
|    azureRol    |            Rol de Azure (**Aplica solo para los recursos provenientes de Azure**)            | String |     Y     |
| resourcesGroup | Grupo de recursos al que pertenece (**Aplica solo para los recursos provenientes de Azure**) | String |     Y     |
|   azureName    |  Nombre que interpretara en azure (**Aplica solo para los recursos provenientes de Azure**)  | String |     Y     |
|     region     |                Desplegable encargado de obtener las regiones de los recursos                 | String |     Y     |
|      name      |            Desplegable encargado de obtener el nombre de la instancia del recurso            | String |     Y     |
|      type      |       Desplegable encargado de obtener el tipo de propiedades relacionadas al recurso        | String |     Y     |
|  billingType   |                   Desplegable encargado de obtener el tipo de facturación                    | String |     Y     |
|    quantity    |                       Cantidad de Gb / Hrs / Etc asociadas al recurso                        | Number |     Y     |

### Servicios consumidos por el componente Estimates

|                       Path API                        |                                     Description                                     | Método de transferencia | Método HTTP |
| :---------------------------------------------------: | :---------------------------------------------------------------------------------: | :---------------------: | :---------: |
|    **_/PROXY_AMBIENTE_URL/azurePrices/regionNew_**    |                   Servicio encargado de traer todas las regiones                    |          REST           |    POST     |
|  **_/PROXY_AMBIENTE_URL/azurePrices/productNames_**   | Servicio encargado de traer los nombres de las instancias pertenecientes al recurso |          REST           |    POST     |
| **_/PROXY_AMBIENTE_URL/azurePrices/getArmSkuNames_**  | Servicio encargado de traer los tipos de propiedades para el recurso (**ARM SKU**)  |          REST           |    POST     |
| **_/PROXY_AMBIENTE_URL/azurePrices/getArmSkuNames_**  | Servicio encargado de traer los tipos de propiedades para el recurso (**ARM SKU**)  |          REST           |    POST     |
|    **_/PROXY_AMBIENTE_URL/azurePrices/getTypes_**     |      Servicio encargado de traer los tipos de facturación asociados al recurso      |          REST           |    POST     |
|    **_/PROXY_AMBIENTE_URL/azurePrices/getPrices_**    |   Servicio encargado de traer los precios en base a las caracteristicas asociadas   |          REST           |    POST     |
| **_/PROXY_AMBIENTE_URL/azurePrices/costTransversal_** |               Servicio encargado de obtener los costos transversales                |          REST           |    POST     |

Al ingresar los campos mencionados anteriormente se obtiene la información referente a los precios y se despliega en la tabla que se muestra en la siguiente imagen

![Estimate Example Two](img/estimateExTwo.png)

Al llenar todos los campos, tanto del formulario de usuario, como del estimado, se habilita el botón de guardado, el cual ejecuta una función que llama el método encargado de realizar el almacenamiento de la información en la base de datos y también ejecuta el envió del correo al usuario PO que se asignó anteriormente en el campo **email**, a continuación, podrás encontrar más información sobre el endpoint.

|                         Path API                          |                     Description                      | Método de transferencia | Método HTTP |
| :-------------------------------------------------------: | :--------------------------------------------------: | :---------------------: | :---------: |
|        **_/PROXY_AMBIENTE_URL/listTeams/create_**         |    Servicio encargado de la creación del estimado    |          REST           |    POST     |
| **_/PROXY_AMBIENTE_URL/sendgrid/sendMailCreateEstimate_** | Servicio encargado de enviar el correo al usuario PO |          REST           |    POST     |

[Volver al Índice](#índice)

### 4. Edición y Eliminación

El usuario con rol Arquitecto cuenta con permisos para editar y eliminar estimados creados con anterioridad, para esto es necesario completar estos pasos en el [Formulario de información de usuario](#1-formulario-de-información-de-usuario)

- Seleccionar la célula a la que pertenece el proyecto
- Seleccionar un el proyecto donde se creo el estimado que se desea consultar
- Al seleccionar el proyecto se llama al endpoint **getEstimatesByProjectAndCell** el cual es el encargado de traer los estimados en base al proyecto

Cumplidos estos pasos obtenemos la lista de los estimados, donde encontramos las opciones de ingresar al link GLPI, descargar el PDF, visualizar los recursos que pertenecen al estimado, eliminar y editar.

![Estimate Actions](img/estimateActions.png)

|                        Path API                        |                     Description                     | Método de transferencia | Método HTTP |
| :----------------------------------------------------: | :-------------------------------------------------: | :---------------------: | :---------: |
|       **_/PROXY_AMBIENTE_URL/listTeams/delete_**       |  Servicio encargado de la eliminación del estimado  |          REST           |    POST     |
|     **_/PROXY_AMBIENTE_URL/listTeams/actualizar_**     |    Servicio encargado de actualizar el estimado     |          REST           |    POST     |
| **_/PROXY_AMBIENTE_URL/utilities/generateAndSavePdf_** | Servicio encargado de descargar el PDF del estimado |          REST           |    POST     |

[Volver al Índice](#índice)

### 5. Células y Trenes

![Cells And Trains](img/cellsAndTrains.png)

Este componente solo esta disponible para el rol de Arquitecto y es el encargado de parametrizar la información referente a las células y trenes, aquí, el usuario puede gestionar el crud completo (ver, crear, editar y eliminar). Consta de ocho servicios de backend los cuales se van a explicar a detalle en la siguiente tabla.

### Servicios consumidos por el componente Células y Trenes

|                           Path API                           |                         Description                         | Método de transferencia | Método HTTP |
| :----------------------------------------------------------: | :---------------------------------------------------------: | :---------------------: | :---------: |
|         **_/PROXY_AMBIENTE_URL/listTeams/getTeams_**         | Servicio encargado de obtener la información de los trenes  |          REST           |    POST     |
|       **_/PROXY_AMBIENTE_URL/listTeams/createTrain_**        |       Servicio encargado de la creación de los trenes       |          REST           |    POST     |
|       **_/PROXY_AMBIENTE_URL/listTeams/updateTrain_**        |    Servicio encargado de la actualización de los trenes     |          REST           |     PUT     |
| **_/PROXY_AMBIENTE_URL/listTeams/deleteTrain?idTrain={ID}_** |     Servicio encargado de la eliminación de los trenes      |          REST           |    POST     |
|         **_/PROXY_AMBIENTE_URL/listTeams/allCells_**         | Servicio encargado de obtener la información de las células |          REST           |    POST     |
|        **_/PROXY_AMBIENTE_URL/utilities/createCell_**        |       Servicio encargado de la creación de la célula        |          REST           |    POST     |
|        **_/PROXY_AMBIENTE_URL/utilities/updateCell_**        |     Servicio encargado de la actualización de la célula     |          REST           |     PUT     |
|  **_/PROXY_AMBIENTE_URL/utilities/deleteCell?idCell={id}_**  |      Servicio encargado de la eliminación de la célula      |          REST           |    POST     |
