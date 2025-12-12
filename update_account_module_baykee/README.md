# README – Account Module Customization

## Overview
This module extends Odoo's Accounting application by introducing several customizations. 
The main objectives are: 
- Automating analytic data on invoices 
- Enhancing payment posting process 
- Applying strict security on attachments 
- Implementing a **multi-level approval workflow** for journal entries and invoices 

---

## Features

### 1. Invoice Line Data Automation
**Model:** `account.move` 
- Overrides `create()` and `write()` methods. 
- Automatically fills **invoice line labels** with `invoice_origin` if empty. 
- Automatically applies **analytic tags** and **analytic accounts** to invoice lines. 

 Ensures invoice lines always contain required data without manual entry. 

---

### 2. Payment Posting Enhancement
**Model:** `account.payment` 
- Extends `action_post()` method. 
- Posts related **journal entry (account.move)** together with the payment. 
- Automatically creates **paired internal transfer payments** when missing. 

 Keeps payments and journal entries synchronized. 

---

### 3. Attachment Security Restrictions
**Model:** `ir.attachment` 
- Only **internal users (employees)** can access attachments. 
- Superusers/admins have full access. 
- Access rights on related models are verified before allowing read/write. 

 Protects sensitive documents from unauthorized access. 

---

### 4. Multi-Level Approval Workflow
**Model:** `account.move` 

#### Custom States:
- `draft → check → coo approval → ceo approval → approved → posted` 
- Extra states: `rejected`, `cancel` 

#### Additional Fields:
- **Check Stage:** `checked_uid`, `checked_date` 
- **COO Stage:** `coo_uid`, `coo_date` 
- **CEO Stage:** `ceo_uid`, `ceo_date` 
- **Post Stage:** `post_uid`, `post_date` 

#### Key Logic:
- Default journal selection based on context and move type. 
- Custom sequence management for numbering entries by journal and date. 
- Approval flow with rejection and re-submission options. 
- Post action records the responsible user and timestamp. 

 Introduces full control and traceability in financial approvals. 

---

## Approval Workflow Diagram
```
Draft → Check → COO Approval → CEO Approval → Approved → Posted
                   ↓
                Rejected
```

---

## Installation
1. Copy this module to your Odoo `addons` directory. 
2. Restart your Odoo server: 
   ```bash
   ./odoo-bin -c odoo.conf -u <module_name>
   ``` 
3. The new features will be available inside the Accounting application. 

---

## Benefits
- Automates invoice line data 
- Synchronizes payments and journal entries 
- Secures attachments against unauthorized access 
- Adds a multi-step approval workflow for stronger financial control 
