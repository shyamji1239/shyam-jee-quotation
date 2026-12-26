import streamlit as st
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import io

# Page Configuration
st.set_page_config(page_title="Spare Parts Quotation Generator", page_icon="⚙️", layout="wide")

st.title("⚙️ Spare Parts Quotation Generator")
st.write("Create professional quotations for your clients instantly.")

# Layout: Firm Details & Client Details
col1, col2 = st.columns(2)

with col1:
    st.subheader("Your Firm Details")
    firm_name = st.text_input("Firm Name", "SHYAM JEE REFRIGERATION")
    firm_contact = st.text_input("Contact / Email", "shyamjeerefrigeration@gmail.com")

with col2:
    st.subheader("Client Details")
    client_name = st.text_input("Client Name", placeholder="eka")
    client_phone = st.text_input("Client Phone", placeholder="9897290935")
    vehicle_model = ""

st.markdown("---")
st.subheader("Spare Parts List")

# Initialize session state for holding items securely using unique dictionary keys
if 'parts_list' not in st.session_state:
    st.session_state['parts_list'] = [{'part_name': '', 'quantity': 1, 'price': 0.0}]

# Function to add a row
def add_row():
    st.session_state['parts_list'].append({'part_name': '', 'quantity': 1, 'price': 0.0})

# Function to remove a row
def remove_row(index):
    if len(st.session_state['parts_list']) > 1:
        st.session_state['parts_list'].pop(index)

# Render item input rows dynamically
for idx, item in enumerate(st.session_state['parts_list']):
    r_col1, r_col2, r_col3, r_col4, r_col5 = st.columns([4, 1, 2, 2, 1])
    
    with r_col1:
        st.session_state['parts_list'][idx]['part_name'] = st.text_input(f"Part Description #{idx+1}", value=item['part_name'], key=f"part_{idx}")
    with r_col2:
        st.session_state['parts_list'][idx]['quantity'] = st.number_input(f"Qty #{idx+1}", min_value=1, value=int(item['quantity']), key=f"qty_{idx}")
    with r_col3:
        st.session_state['parts_list'][idx]['price'] = st.number_input(f"Unit Price #{idx+1}", min_value=0.0, step=0.5, value=float(item['price']), key=f"price_{idx}")
    
    # Calculate row total
    row_total = st.session_state['parts_list'][idx]['quantity'] * st.session_state['parts_list'][idx]['price']
    with r_col4:
        st.write("") # layout spacing
        st.write(f"Total: ₹{row_total:,.2f}")
    with r_col5:
        st.write("") # layout spacing
        if st.button("❌", key=f"del_{idx}"):
            remove_row(idx)
            st.rerun()

st.button("➕ Add Another Part", on_click=add_row)

st.markdown("---")

# Discount, Packing & Forwarding, Tax and Final Calculations
col_calc1, col_calc2 = st.columns(2)

with col_calc2:
    subtotal = sum(item['quantity'] * item['price'] for item in st.session_state['parts_list'])
    discount_pct = st.number_input("Discount (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.5)
    packing_charges = st.number_input("Packing & Forwarding Charges (₹)", min_value=0.0, value=0.0, step=10.0)
    tax_rate = st.number_input("Tax Rate (%)", min_value=0.0, max_value=100.0, value=18.0, step=0.5)
    
    discount_amount = subtotal * (discount_pct / 100)
    taxable_amount = (subtotal - discount_amount) + packing_charges
    tax_amount = taxable_amount * (tax_rate / 100)
    final_total = taxable_amount + tax_amount
    
    st.write(f"Subtotal: ₹{subtotal:,.2f}")
    if discount_pct > 0:
        st.write(f"Discount ({discount_pct}%): -₹{discount_amount:,.2f}")
    if packing_charges > 0:
        st.write(f"Packing & Forwarding: ₹{packing_charges:,.2f}")
    st.write(f"Taxable Amount: ₹{taxable_amount:,.2f}")
    st.write(f"Tax Amount ({tax_rate}%): ₹{tax_amount:,.2f}")
    st.write(f"### Grand Total: ₹{final_total:,.2f}")

# PDF Generation Function
def generate_pdf():
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=24, textColor=colors.HexColor("#1A365D"), spaceAfter=12)
    normal_style = styles['Normal']
    
    # Header Info
    story.append(Paragraph(f"<b>QUOTATION</b>", title_style))
    story.append(Paragraph(f"<b>From:</b> {firm_name} ({firm_contact})", normal_style))
    story.append(Paragraph(f"<b>To:</b> {client_name} | <b>Phone:</b> {client_phone}", normal_style))
    if vehicle_model:
        story.append(Paragraph(f"<b>Vehicle/Model:</b> {vehicle_model}", normal_style))
    story.append(Spacer(1, 20))
    
    # Table Data
    data = [["Part Description", "Qty", "Unit Price", "Total"]]
    for item in st.session_state['parts_list']:
        if item['part_name']:
            t_row = item['quantity'] * item['price']
            data.append([item['part_name'], str(item['quantity']), f"INR {item['price']:,.2f}", f"INR {t_row:,.2f}"])
            
    data.append(["", "", "Subtotal:", f"INR {subtotal:,.2f}"])
    if discount_pct > 0:
        data.append(["", "", f"Discount ({discount_pct}%):", f"-INR {discount_amount:,.2f}"])
    if packing_charges > 0:
        data.append(["", "", "Packing & Forwarding:", f"INR {packing_charges:,.2f}"])
    data.append(["", "", f"Tax ({tax_rate}%):", f"INR {tax_amount:,.2f}"])
    data.append(["", "", "Grand Total:", f"INR {final_total:,.2f}"])
    
    # Table Styling
    summary_rows = 3 + (1 if discount_pct > 0 else 0) + (1 if packing_charges > 0 else 0)
    t = Table(data, colWidths=[250, 40, 100, 110])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1A365D")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('GRID', (0, 0), (-1, -(summary_rows + 1)), 0.5, colors.grey),
        ('LINEABOVE', (2, -summary_rows), (3, -1), 1, colors.black),
        ('FONTNAME', (2, -1), (3, -1), 'Helvetica-Bold'),
    ]))
    
    story.append(t)
    doc.build(story)
    buffer.seek(0)
    return buffer

# Download Button
st.markdown("### 🖨️ Step 4: Export Quotation")
pdf_data = generate_pdf()
st.download_button(
    label="📥 Download Quotation PDF",
    data=pdf_data,
    file_name=f"quotation_{client_name.replace(' ', '_') if client_name else 'parts'}.pdf",
    mime="application/pdf"
)
