# FBIS-CASE-DIZLOG-001 --- DizLog Business Platform Reference

**Classification:** External reference / case study\
**Status:** Research evidence; not an FDG standard

## Purpose

Preserve the DizLog analysis as reusable FBIS competitive and
architectural intelligence.

## Reference

DizLog demonstrates an SMB-oriented integrated business platform
spanning POS/sales, inventory, purchasing, customers, employees,
accounting, projects, online commerce, and reporting. The principal
architectural lesson is not the screen design; it is the use of shared
business transactions to feed a common operational and financial
information layer.

## FDG Extraction

### ADOPT

-   common customer and supplier masters
-   product/service catalog
-   inventory and stock movement
-   sales and purchasing transactions
-   invoicing and payments
-   accounting linkage
-   multi-location concepts
-   projects and reporting

### ADAPT

-   online store and B2B capabilities
-   HR/payroll according to the applicable business and Philippine
    requirements
-   vertical business templates

### ENHANCE

-   business intelligence
-   operational intelligence
-   engineering/asset intelligence
-   evidence and assumption tracking
-   decision support
-   reusable cross-project data architecture

### DO NOT COPY

Do not create a screen-by-screen DizLog clone. Treat DizLog as evidence
for common business primitives and integrated workflows.

## Architectural Lesson

`Business activity → transactions → business data → financial meaning → analytics → decisions`

## Connected FDG Knowledge

-   \[\[11_FDG_Business_Intelligence_System/06_Business_Architecture/FBIS-ARCH-CBC-001 -
    FDG Common Business Core Architecture\|FDG Common Business Core
    Architecture\]\]
-   \[\[11_FDG_Business_Intelligence_System/13_Database/FBIS-DATA-CBDM-001 -
    Philippine Common Business Data Model\|Philippine Common Business
    Data Model\]\]
-   \[\[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-ODOO-OGIS-001 -
    Odoo OGIS Hospitality Reference\|Odoo / OGIS Hospitality
    Reference\]\]
-   \[\[20_FDG_Project_Intelligence_Systems/02_Project_Ideas/FPJIS-IDEA-0001 -
    FDG Business Platform\|FDG Business Platform project idea\]\]
-   \[\[11_FDG_Business_Intelligence_System_Master_Index\|FBIS Master
    Index\]\]

## External Sources

-   https://web.dizlog.com/demo
-   https://helpcenter.dizlog.com/en/

## Validated Repository Links

- [[11_FDG_Business_Intelligence_System/06_Business_Architecture/FBIS-ARCH-CBC-001 - FDG Common Business Core Architecture|FDG Common Business Core]]
- [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FPJIS-IDEA-0001 - FDG Business Platform|FDG Business Platform idea]]

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[11_FDG_Business_Intelligence_System/13_Case_Studies/13_Case_Studies_Master_Index|13 Case Studies Master Index]] → this document

## Hospitality implementation relationship — 2026-10-07

The DizLog lesson—shared business primitives feeding integrated operational/financial intelligence—is now applied to hospitality through:

[[20_FPJIS_FDG_Project_Intelligence_System/34_Hospitality_Operations_and_Hotel_Management_Blueprints/00_Master_Index|FDG Hospitality Operations & Hotel Management Blueprint Package]].

Hospitality does not duplicate customer, supplier, employee, product/service, inventory, purchasing, payment or accounting primitives. It adds hotel-specific room, reservation, stay, folio, housekeeping and distribution semantics.

## Detailed follow-up dossier — 2026-12-14

The current-state reverse-engineering detail (modules, packaging, public API, integrations, hospitality and construction verticals) is in [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-DIZLOG-002 - DizLog Cloud ERP Reverse-Engineering Dossier|FBIS-CASE-DIZLOG-002]]. The original text above is preserved unchanged. Source note: `https://helpcenter.dizlog.com/en/` listed under External Sources returned HTTP 404 on 2026-12-14.
