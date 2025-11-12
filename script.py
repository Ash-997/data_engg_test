import json
import csv
#starting the process by reading the file
with open("data.txt", "r") as f:
    data = f.read()  #

#extracting ID from row data
def getting_id(strings):
    try:
        if int(strings[1][1:]):
            return {"Part Number": strings[1]}
    except:
        return {"Part Number": ''}

#extracting names and encoded strings
def extract_upper_and_encoded(strings):
    result = []
    for s in strings:
        v = s.replace(" ", "")
        v = v.replace("D\\'", "")
        v = v.replace("-", "")
        
        # Include if contains \x
        if r"\x" in v:
            result.append(s)
        # Include if all uppercase letters (excluding numbers and symbols)
        elif v.isupper() and v.isalpha():
            result.append(s)

    # Create fixed keys
    keys = ['Part Name English', 'Part Name Language 1', 'Part Name Language 2', 'Part Name Language 3', 'Part Name Language 4', 'Part Name Language 5']
    result_dict = {}

    # Assign extracted values to keys
    for i, key in enumerate(keys):
        result_dict[key] = result[i] if i < len(result) else ''

    return result_dict

#extracting part number
def extract_part_number(strings):
    for s in strings:
        if s.count('.') == 3:
                return {"Part Number in Other Format": s}
    return {"Part Number in Other Format": ''}  

#extracting reference number
def extract_ref_number(strings):
    for s in strings:
        try:
            if int(s) and len(s) == 8:
                return {"Reference Number": s}
        except:
            continue
    return {"Reference Number": ''}        

#extracting additional info 
def additionaInfo(merge_dict , l1):
    try:
        if merge_dict['Reference Number'] != '':
            ref_num_ind = l1.index(merge_dict['Reference Number'])
            add_info = l1[ref_num_ind +1:]
            if len(add_info) > 1:
                return {"Additional Information": add_info[0] , "Extra Data": '___'.join(add_info[1:])}
            elif len(add_info) == 1:
                return {"Additional Information": add_info[0] , "Extra Data":''}
            else:
                return {"Additional Information": '' , "Extra Data":''}
        else:
            return {"Additional Information": '' , "Extra Data":''}
    except Exception as e   :
        return {"Additional Information": '' , "Extra Data":''}
    
output = []
for i in range(1,60):
    row_start_code = fr'\x00{i}\x00'      # start of row code ex. \x001\x00
    row_end_code = fr'\x00{i+1}\x00'      # end of row code ex. \x002\x00
    row_start_index = data.find(row_start_code)     #   find start index
    row_end_index = data.find(row_end_code)         #   find end index
    if row_start_index == -1:                       # if start index not found , means row not present
        print(f"{i} -:Row Not Found both")
        continue
    else:
        if row_end_index == -1:                     # if end index not found , means its last row , so we have to find next row start index
            for j in range(1,20):                   # searching for next row end index trying 20 times
                row_end_code = fr'\x00{i+j}\x00'    #incrementing row end code
                row_end_index = data.find(row_end_code)
                if row_end_index != -1:                  # if found break the loop
                    break
        row_data = data[row_start_index:row_end_index]   #slicing the row data
        try:
            row_data_fil = row_data.split(fr'\x00')[1:]     # splitting by \x00 and removing first empty element
            ids = getting_id(row_data_fil)                  # extracting ID
            names = extract_upper_and_encoded(row_data_fil) # extracting names and encoded strings
            part_num = extract_part_number(row_data_fil)    # extracting part number
            refnum = extract_ref_number(row_data_fil)       # extracting ref number
            merge_dict = {"Serial Number" :row_data_fil[0]} |ids | names | part_num |refnum  # merging all dictionaries
            add_info = additionaInfo(merge_dict , row_data_fil) # extracting additional info
            final = merge_dict | add_info                     # final merge
            output.append(final)
        except Exception as e:
            print(e)
            print(f"Error in row {row_data_fil} ")
        


dc = json.dumps(output)
print(type(dc ))
df = open('data_file.csv', 'w')

# Now write to CSV
with open('data_file.csv', 'w', newline='', encoding='utf-8') as f:
    # Use DictWriter if you have dictionaries
    writer = csv.DictWriter(f, fieldnames=output[0].keys())
    writer.writeheader()
    writer.writerows(output)

print(" CSV file created successfully.")
