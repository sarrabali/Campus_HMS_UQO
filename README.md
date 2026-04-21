# Campus HMS UQO – Semantic Search with Ontop

## Overview

**Campus HMS UQO** is a semantic search project developed for the course **INF6253 – Web sémantique** at **Université du Québec en Outaouais (UQO)**.

This project explores the concepts presented in the article *Ontop: Answering SPARQL Queries over Relational Databases* and applies them in a concrete university use case. The main objective is to make relational data easier to access by allowing users to search through a semantic layer instead of interacting directly with SQL tables.

The system uses an **Ontology-Based Data Access (OBDA)** approach:
- data remains stored in a **PostgreSQL** relational database
- the domain is modeled with an **OWL ontology**
- **Ontop** connects the ontology to the database through mappings
- **SPARQL** queries are automatically translated into **SQL**
- a **Flask** web interface allows users to search data more easily

---

## Project Goal

The purpose of this project is to show how semantic technologies can improve access to university data.

Instead of requiring users to know:
- the database structure
- table relationships
- SQL syntax

the system allows them to search information through a more meaningful and semantic representation of the domain.

---

## Technologies Used

- **PostgreSQL** — relational database
- **OWL** — ontology modeling
- **Protégé** — ontology design
- **Ontop** — OBDA mappings and SPARQL-to-SQL translation
- **SPARQL** — semantic querying
- **Python / Flask** — backend and web application
- **HTML / CSS** — frontend

---

## System Architecture

The system is organized into five layers:

1. **PostgreSQL Database**  
   Stores the relational data of the university domain.

2. **OWL Ontology**  
   Represents the domain semantically using classes, object properties, and data properties.

3. **Ontop Mappings**  
   Connect the relational schema to the ontology.

4. **SPARQL Query Engine**  
   Receives SPARQL queries and translates them into SQL.

5. **Flask Web Frontend**  
   Allows users to perform searches and display results in a simple interface.

---

## Domain Modeled

The project models a university environment called **Campus HMS UQO**.

### Main entities
- **Personne**
- **Etudiant**
- **Professeur**
- **Cours**
- **Specialite**
- **Inscription**

### Examples of object properties
- `appartientASpecialite`
- `enseigneCours`
- `aInscription`
- `inscritDansCours`

### Examples of data properties
- `aNom`
- `aPrenom`
- `aEmail`
- `aCodeEtudiant`
- `aCodeCours`
- `aNomCours`
- `aCodeSpecialite`
- `aNomSpecialite`
- `aTrimestre`
- `aNoteFinale`

---

## Database Content

The relational database was created manually for the project and contains five main tables:

- `specialite`
- `etudiant`
- `professeur`
- `cours`
- `inscription`

The data was designed to cover several search cases, including:
- searches by student
- searches by professor
- searches by course
- searches by specialty
- partial matches
- ambiguous cases such as students sharing the same name

---

## Features

- Semantic access to relational data
- SPARQL querying without RDF materialization
- Automatic SPARQL-to-SQL translation with Ontop
- Ontology-based modeling of the university domain
- Simple web interface for user-friendly search
- Support for multiple search categories:
  - student
  - professor
  - course
  - specialty

---

## Experimental Results

The system was tested using **20 queries**, with **5 tests for each category**:
- student
- professor
- course
- specialty

### Results
- **Total queries executed:** 20
- **Successful queries:** 17
- **Failed queries:** 3
- **Success rate:** 85%
- **Average response time:** 35.829 ms
- **Minimum response time:** 0.003 ms
- **Maximum response time:** 96.307 ms

These results show that the prototype is globally functional, coherent, and responsive for the intended academic use case.

---

