DW_SCHEMA = """
Base de datos: DW_ECOBPM (SQL Server)
Propósito: Data Warehouse de órdenes de trabajo de la plataforma ECOBPM.

TABLA PRINCIPAL (HECHOS):
Fact_Work_Order
  - Work_Order_Fact_Key INT (PK)
  - Work_Order_Id_FK INT
  - Client_Company_FK INT (FK -> Dim_Company.Company_Key donde Company_Role='CLIENT')
  - Vendor_Company_FK INT (FK -> Dim_Company.Company_Key donde Company_Role='VENDOR')
  - Site_FK INT (FK -> Dim_Site.Site_Key)
  - Priority_FK INT (FK -> Dim_Priority.Priority_Key)
  - Problem_Type_FK INT (FK -> Dim_Problem_Type.Problem_Type_Key)
  - Job_Status_FK INT (FK -> Dim_Job_Status.Job_Status_Key)
  - Created_Date_FK INT (FK -> Dim_Date.Date_Key)
  - Closed_Date_FK INT (FK -> Dim_Date.Date_Key)
  - Days_To_Resolve INT (días entre creación y cierre)
  - Hours_To_Resolve DECIMAL(10,2) (horas exactas de resolución)
  - Met_SLA BIT (1=cumplió el SLA, 0=no cumplió)
  - Was_Reopened BIT (1=fue reabierta, 0=no)

DIMENSIONES:
Dim_Company
  - Company_Key INT (PK)
  - Company_Id INT
  - Company_Name VARCHAR(150)
  - City VARCHAR(100)
  - State VARCHAR(100)
  - Zip VARCHAR(20) (puede ser NULL)
  - Company_Role VARCHAR(10) ('CLIENT' o 'VENDOR')

Dim_Site
  - Site_Key INT (PK)
  - Site_Id INT
  - Site_Name VARCHAR(150)
  - Number VARCHAR(50) (puede ser NULL)
  - City VARCHAR(100)
  - State VARCHAR(100)
  - Zip VARCHAR(20) (puede ser NULL)

Dim_Priority
  - Priority_Key INT (PK)
  - Priority_Id INT
  - Description VARCHAR(100) ('Emergency','Urgent','High','Normal','Low')
  - SLA_Reference_Hours INT (4,24,48,72,168)

Dim_Problem_Type
  - Problem_Type_Key INT (PK)
  - Problem_Type_Id INT
  - Description VARCHAR(150) (HVAC, Electrical, Plumbing, Fire Safety, Security,
    Elevators, Roofing, Lighting, Grounds, Janitorial)

Dim_Job_Status
  - Job_Status_Key INT (PK)
  - Job_Status_Id INT
  - Status_Description VARCHAR(100) (Planning, Pending, In Progress, Completed, Archived)
  - Sub_Status_Id INT (puede ser NULL)
  - Sub_Status_Description VARCHAR(100) (puede ser NULL)
  - Is_Closed BIT (1=cerrada)

Dim_Date
  - Date_Key INT (PK, formato YYYYMMDD)
  - Full_Date DATE
  - Day INT
  - Month INT
  - Month_Name VARCHAR(20)
  - Quarter INT
  - Year INT
  - Is_Weekend BIT (1=fin de semana)
  - Day_Of_Week VARCHAR(15)

REGLAS IMPORTANTES para generar SQL:
- Para filtrar vendors usar: dc.Company_Role = 'VENDOR'
- Para filtrar clientes usar: dc.Company_Role = 'CLIENT'
- Dim_Company aparece dos veces en los joins: una como cliente (Client_Company_FK)
  y otra como vendor (Vendor_Company_FK). Usar alias distintos: dc_client y dc_vendor.
- Las fechas se filtran por Year, Month, Month_Name o Is_Weekend en Dim_Date.
- Met_SLA=1 significa que cumplió el SLA. Met_SLA=0 significa que lo incumplió.
- Was_Reopened=1 significa que la orden fue reabierta después de cerrada.
- El período de datos disponible es del 3 de marzo al 18 de junio de 2026.
- Siempre terminar la query con punto y coma.
- Generar solo el SQL, sin explicaciones adicionales ni bloques de código markdown.
"""
