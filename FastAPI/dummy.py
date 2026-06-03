# import requests

# url = "http://127.0.0.1:8000/students"

# data = {
#     "student_id": 2,
#     "student_name": "Rahul",
#     "student_section": "ece"
# }

# response = requests.post(url, json=data)
# print(response.json())

import requests

# 🔹 Add student
# post_url = "http://127.0.0.1:8000/students"

# data = {
#     "student_id": 3,
#     "student_name": "Rahul",
#     "student_section": "ece"
# }

# requests.post(post_url, json=data)

# 🔹 PATCH → partial update (only section)
patch_url = "http://127.0.0.1:8000/students/3"

patch_data = {
    "student_section": "csm"
}

patch_response = requests.patch(patch_url, json=patch_data)

print("PATCH:", patch_response.json())

# # 🔹 GET all students
# get_url = "http://127.0.0.1:8000/"

# response = requests.get(get_url)

# print("GET:", response.json())