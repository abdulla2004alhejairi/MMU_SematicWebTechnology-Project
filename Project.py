#!/usr/bin/env python
# coding: utf-8

# In[10]:


from rdflib import Graph, Namespace, URIRef, Literal, RDF
from rdflib.namespace import XSD, OWL, RDFS
import os

EX = Namespace("http://example.org/health#")
patient_graph = Graph()


# In[11]:


# Load RDF or create new ontology
if os.path.exists("patients.ttl"):
    patient_graph.parse("patients.ttl", format="turtle")
else:
    patient_graph.bind("ex", EX)
    patient_graph.bind("owl", OWL)
    patient_graph.add((EX[""], RDF.type, OWL.Ontology))
    patient_graph.add((EX.Patient, RDF.type, OWL.Class))
    patient_graph.add((EX.PatientCondition, RDF.type, OWL.Class))

    for prop, rng in [
        ("hasName", XSD.string),
        ("hasAge", XSD.integer),
        ("hasGender", XSD.string),
        ("hasBirthDate", XSD.date),
        ("hasCondition", EX.PatientCondition)
    ]:
        patient_graph.add((EX[prop], RDF.type, OWL.DatatypeProperty))
        patient_graph.add((EX[prop], RDFS.domain, EX.Patient))
        patient_graph.add((EX[prop], RDFS.range, rng))

    conditions = {
        "Undetermined": "Awaiting evaluation by a physician.",
        "Good": "Stable and comfortable with normal vital signs.",
        "Fair": "Minor complications; stable vital signs.",
        "Serious": "Acutely ill; vital signs may be unstable.",
        "Critical": "Major complications; unstable vital signs.",
        "Deceased": "Confirmed deceased; details withheld.",
        "TreatedAndTransferred": "Treated and moved to another facility."
    }

    for label, comment in conditions.items():
        uri = EX[label]
        patient_graph.add((uri, RDF.type, EX.PatientCondition))
        patient_graph.add((uri, RDFS.label, Literal(label)))
        patient_graph.add((uri, RDFS.comment, Literal(comment)))


# In[15]:


# Main Application
def main():
    while True:
        print("\nSemantic Healthcare App")
        print("1. List all patients")
        print("2. Add new patient")
        print("3. Delete patient by name")
        print("4. Update patient condition")
        print("5. Count total patients")
        print("6. Search patients by condition")
        print("7. Search patients by minimum age")
        print("8. List patients with condition description")
        print("9. Exit")

        choice = input("Select an option: ")
        if choice == "1":
            list_all_patients()
        elif choice == "2":
            add_new_patient()
        elif choice == "3":
            delete_patient_by_name()
        elif choice == "4":
            update_patient_condition()
        elif choice == "5":
            count_patients()
        elif choice == "6":
            search_by_condition()
        elif choice == "7":
            search_by_min_age()
        elif choice == "8":
            list_patients_with_condition_details()
        elif choice == "9":
            save_graph()
            print("Saved RDF to patients.ttl. Goodbye!")
            break
        else:
            print("Invalid option.")

def add_new_patient():
    pid = "P" + str(len(list(patient_graph.subjects(RDF.type, EX.Patient))) + 1).zfill(3)
    uri = URIRef(EX[pid])
    name = input("Name: ")
    age = input("Age: ")
    gender = input("Gender(M/F): ")
    birthdate = input("Birthdate (YYYY-MM-DD): ")

    print("\nSelect patient condition:")
    condition_labels = [
        "Undetermined", "Good", "Fair", "Serious", "Critical", "Deceased", "TreatedAndTransferred"
    ]
    for i, label in enumerate(condition_labels, start=1):
        print(f"{i}. {label}")
    choice = ""
    while choice not in map(str, range(1, 8)):
        choice = input("Enter choice (1–7): ")
    selected_uri = EX[condition_labels[int(choice) - 1]]

    patient_graph.add((uri, RDF.type, EX.Patient))
    patient_graph.add((uri, EX.hasName, Literal(name)))
    patient_graph.add((uri, EX.hasAge, Literal(age, datatype=XSD.integer)))
    patient_graph.add((uri, EX.hasGender, Literal(gender)))
    patient_graph.add((uri, EX.hasBirthDate, Literal(birthdate, datatype=XSD.date)))
    patient_graph.add((uri, EX.hasCondition, selected_uri))

    print(f"Added patient {name} with condition: {condition_labels[int(choice) - 1]}")

def list_all_patients():
    query = '''
    PREFIX ex: <http://example.org/health#>
    SELECT ?name ?age ?gender ?birthdate ?condition WHERE {
        ?p a ex:Patient ;
           ex:hasName ?name .
        OPTIONAL { ?p ex:hasAge ?age }
        OPTIONAL { ?p ex:hasGender ?gender }
        OPTIONAL { ?p ex:hasBirthDate ?birthdate }
        OPTIONAL { ?p ex:hasCondition ?condition }
    }
    '''
    results = patient_graph.query(query, initNs={"ex": EX})
    for row in results:
        print(f"- {row.name}, Age: {row.age}, Gender: {row.gender}, DOB: {row.birthdate}, Condition URI: {row.condition}")

def delete_patient_by_name():
    name = input("Enter name to delete: ")
    for s in patient_graph.subjects(RDF.type, EX.Patient):
        if patient_graph.value(s, EX.hasName) == Literal(name):
            patient_graph.remove((s, None, None))
            print(f"Deleted {name}")
            return
    print("Patient not found.")

def update_patient_condition():
    name = input("Enter name to update: ")
    print("\nSelect new condition:")
    labels = [
        "Undetermined", "Good", "Fair", "Serious", "Critical", "Deceased", "TreatedAndTransferred"
    ]
    for i, label in enumerate(labels, 1):
        print(f"{i}. {label}")
    choice = input("Enter choice (1–7): ")
    selected_uri = EX[labels[int(choice)-1]]

    for s in patient_graph.subjects(RDF.type, EX.Patient):
        if patient_graph.value(s, EX.hasName) == Literal(name):
            patient_graph.set((s, EX.hasCondition, selected_uri))
            print(f"Updated {name}'s condition.")
            return
    print("Patient not found.")

def count_patients():
    print(f"Total patients: {len(set(patient_graph.subjects(RDF.type, EX.Patient)))}")

def search_by_condition():
    label = input("Enter condition label to search (e.g. Critical): ")
    condition_uri = EX[label]
    query = f'''
    PREFIX ex: <http://example.org/health#>
    SELECT ?name WHERE {{
        ?p a ex:Patient ;
           ex:hasName ?name ;
           ex:hasCondition <{condition_uri}> .
    }}
    '''
    results = patient_graph.query(query, initNs={"ex": EX})
    for row in results:
        print(f"- {row.name}")

def search_by_min_age():
    age = input("Minimum age: ")
    query = f'''
    PREFIX ex: <http://example.org/health#>
    SELECT ?name ?age WHERE {{
        ?p a ex:Patient ;
           ex:hasName ?name ;
           ex:hasAge ?age .
        FILTER(xsd:integer(?age) >= {age})
    }}
    '''
    results = patient_graph.query(query, initNs={"ex": EX, "xsd": XSD})
    for row in results:
        print(f"- {row.name}, Age: {row.age}")

def list_patients_with_condition_details():
    query = '''
    PREFIX ex: <http://example.org/health#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?name ?label ?desc WHERE {
        ?p a ex:Patient ;
           ex:hasName ?name ;
           ex:hasCondition ?cond .
        ?cond rdfs:label ?label ;
              rdfs:comment ?desc .
    }
    '''
    results = patient_graph.query(query, initNs={"ex": EX, "rdfs": RDFS})
    for row in results:
        print(f"- {row.name}: {row.label} — {row.desc}")

def save_graph():
    patient_graph.serialize("patients.ttl", format="turtle")

if __name__ == "__main__":
    main()


# In[ ]:




