import streamlit as st
from pypdf import PdfReader, PdfWriter, Transformation
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
import io
import base64

st.set_page_config(page_title="Levi's Master Printer Pro", layout="wide")

def process_labels_final_align(uploaded_files):
    writer = PdfWriter()

    for uploaded_file in uploaded_files:
        reader = PdfReader(uploaded_file)
        file_name = uploaded_file.name.rsplit('.', 1)[0].upper()

        for page in reader.pages:
            orig_w = float(page.mediabox.width)
            orig_h = float(page.mediabox.height)
            
            packet = io.BytesIO()
            can = canvas.Canvas(packet, pagesize=(orig_w, orig_h))
            
            # --- Anti-Cut Font Settings ---
            can.setFont("Helvetica-Bold", 18)
            can.setFillColorRGB(0,0,0) 
            
            # X=7 (approx 0.1 inch) aur Y=orig_h - 25 (Top Safe Zone)
            # Isse file name ab nahi katega
            can.drawString(7, orig_h - 25, file_name)
            can.save()
            
            packet.seek(0)
            header_page = PdfReader(packet).pages[0]

            # Adaptive Scaling for Batch
            scale_x = 1.0  
            scale_y = (orig_h - 35) / orig_h 
            
            # Data positioning with 0.1 gap from header
            op = Transformation().scale(sx=scale_x, sy=scale_y).translate(tx=0, ty=8)
            page.add_transformation(op)
            
            header_page.merge_page(page)
            writer.add_page(header_page)

    output = io.BytesIO()
    writer.write(output)
    output.seek(0)
    return output

st.title("⚡ Levi's Master Printer (Speed Optimized)")

uploaded_files = st.file_uploader("Upload PDF Files", type="pdf", accept_multiple_files=True)

if uploaded_files:
    final_pdf_io = process_labels_final_align(uploaded_files)
    pdf_bytes = final_pdf_io.getvalue()
    b64_data = base64.b64encode(pdf_bytes).decode('utf-8')

    # Direct Print Function
    print_js = f"""
        <script>
        function printLabel() {{
            const b64 = "{b64_data}";
            const bin = atob(b64);
            const array = new Uint8Array(bin.length);
            for (let i = 0; i < bin.length; i++) array[i] = bin.charCodeAt(i);
            const blob = new Blob([array], {{type: 'application/pdf'}});
            const url = URL.createObjectURL(blob);
            const w = window.open(url);
            w.onload = function() {{ w.print(); }};
        }}
        </script>
        <button onclick="printLabel()" style="background-color: #000; color: #fff; padding: 20px; border-radius: 12px; width: 100%; font-size: 20px; font-weight: bold; cursor: pointer; border: none;">
            🖨️ DIRECT PRINT NOW
        </button>
    """

    col1, col2 = st.columns([1, 1])
    with col1:
        st.components.v1.html(print_js, height=100)
        st.download_button("💾 Download Batch PDF", pdf_bytes, file_name="Levi_Final_Ready.pdf", use_container_width=True)
    
    with col2:
        st.info("💡 **Alignment Info:** File name ko Safe Zone (7px andar) kar diya gaya hai taake 6.0 speed par cutting na ho.")

    st.write("---")
    st.subheader("Final Preview")
    pdf_display = f'<iframe src="data:application/pdf;base64,{b64_data}" width="100%" height="800px"></iframe>'
    st.markdown(pdf_display, unsafe_allow_html=True)