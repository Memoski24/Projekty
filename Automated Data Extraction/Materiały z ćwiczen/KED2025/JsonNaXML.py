import json
import xml.dom.minidom as md
#import os


def JsonToXML(json_file: str, xml_file: str):
    with open(json_file, "r") as f:
        data = json.load(f)

    doc = md.Document()
    root = doc.createElement("data")
    doc.appendChild(root)

    for node_key, node_data in data.items():
        node = doc.createElement("id")
        node.setAttribute("id", node_key.split("_")[1])

        name_unit = doc.createElement("Name")
        name_unit.appendChild(doc.createTextNode(node_data["Name"]))
        node.appendChild(name_unit)

        surname_element = doc.createElement("Variant")
        surname_element.appendChild(doc.createTextNode(str(node_data["Variant"])))
        node.appendChild(surname_element)

        surname_element = doc.createElement("q")
        surname_element.appendChild(doc.createTextNode(str(node_data["q"])))
        node.appendChild(surname_element)

        root.appendChild(node)

    with open(xml_file, "w") as xml_f:
        doc.writexml(xml_f, indent="\t", newl="\n", addindent="\t")


json_file = "file3.json"
xml_file = "file3.xml"
JsonToXML(json_file, xml_file)
