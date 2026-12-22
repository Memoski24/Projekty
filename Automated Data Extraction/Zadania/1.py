import json
import xml.dom.minidom as md
import os


#TUTAJ NAZWA PLIKU
my_dict = json.load(open("draft.json"))

#TU TWORZYMY BASE
myXML = md.Document()
myRoot = myXML.createElement("root")
myXML.appendChild(myRoot)

#XML
def create_tag(name, value, parent):

    def create_tags(tags, i_parent):
        for n, v in enumerate(tags):
            if type(v) == dict:
                createtag(f"tag{n}", v, i_parent)
                continue
            itag = myXML.createElement(f"tag{n}")
            i_parent.appendChild(i_tag)
            if type(v) == list:
                create_tags(v, i_tag)
            else:
                i_content = myXML.createTextNode(str(v))
                i_tag.appendChild(i_content)

    tag = myXML.createElement(name)
    parent.appendChild(tag)
    if type(value) == dict:
        for v_key, v_val in value.items():
            create_tag(v_key, v_val, tag)
    elif type(value) == list:
        create_tags(value, tag)
    else:
        content = myXML.createTextNode(str(value))
        tag.appendChild(content)


for key, val in my_dict.items():
    create_tag(key, val, myRoot)


print(myXML.toprettyxml())

#USUNIECIE PLIKU WCZESNIEJSZEGO
if os.path.exists("test.xml"):
  os.remove("test.xml")

fh = open("test.xml", "w")
myXML.writexml(fh, addindent="\t", newl="\n")
fh.close()