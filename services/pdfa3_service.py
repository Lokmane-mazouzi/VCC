#pdfa3_service.py
import fitz
import zipfile 
import io 

def generate_file(pdf_bytes,xml_bytes,xml_filename): 
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")

    ## Attaching xml file to the given pdf 
    doc.embfile_add(xml_filename , xml_bytes)
    
    output = io.BytesIO()
    doc.save(output)
    return output.getvalue() 

def extract_files(pdf_bytes):
    doc = fitz.open(stream=pdf_bytes,filetype="pdf") 

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer,"w") as zip_file: 
        ## Add original PDF 
        zip_file.writestr("original.pdf", pdf_bytes)

        ## Extracting all attachments 
        for i in range(doc.embfile_count()) :
            info = doc.embfile_info(i)
            file_data = doc.embfile_get(i)
            zip_file.writestr(info["filename"], file_data)
    return zip_buffer.getvalue()