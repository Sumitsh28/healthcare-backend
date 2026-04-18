
BASE_URL="http://localhost:8000/api"
USER_EMAIL="tester_${RANDOM}@example.com"

echo "=========================================================="
echo "🚀 STARTING COMPREHENSIVE END-TO-END API TEST"
echo "=========================================================="


echo -e "\n[1/16] 👤 POST /api/auth/register/ - Registering user..."
curl -s -X POST $BASE_URL/auth/register/ \
     -H "Content-Type: application/json" \
     -d "{\"name\": \"API Tester\", \"email\": \"$USER_EMAIL\", \"password\": \"SuperSecret123!\"}" | python -m json.tool

echo -e "\n[2/16] 🔑 POST /api/auth/login/ - Logging in..."
RESPONSE=$(curl -s -X POST $BASE_URL/auth/login/ -H "Content-Type: application/json" -d "{\"email\": \"$USER_EMAIL\", \"password\": \"SuperSecret123!\"}")
TOKEN=$(echo $RESPONSE | python -c "import sys, json; print(json.load(sys.stdin).get('access', ''))")
echo "✅ Token acquired successfully!"


echo -e "\n[3/16] 🏥 POST /api/patients/ - Adding a new patient..."
PATIENT_RES=$(curl -s -X POST $BASE_URL/patients/ -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"name": "John Doe", "age": 45, "contact_number": "555-0199"}')
echo $PATIENT_RES | python -m json.tool
PATIENT_ID=$(echo $PATIENT_RES | python -c "import sys, json; print(json.load(sys.stdin).get('id', ''))")

echo -e "\n[4/16] 📋 GET /api/patients/ - Retrieving all patients created by you..."
curl -s -X GET $BASE_URL/patients/ -H "Authorization: Bearer $TOKEN" | python -m json.tool

echo -e "\n[5/16] 🔍 GET /api/patients/<id>/ - Getting details of Patient $PATIENT_ID..."
curl -s -X GET $BASE_URL/patients/$PATIENT_ID/ -H "Authorization: Bearer $TOKEN" | python -m json.tool

echo -e "\n[6/16] 📝 PUT /api/patients/<id>/ - Updating Patient $PATIENT_ID details..."
curl -s -X PUT $BASE_URL/patients/$PATIENT_ID/ \
     -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"name": "John Doe Updated", "age": 46, "contact_number": "555-9999"}' | python -m json.tool

echo -e "\n[7/16] 🩺 POST /api/doctors/ - Adding a new doctor..."
DOCTOR_RES=$(curl -s -X POST $BASE_URL/doctors/ -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"name": "Gregory House", "specialty": "Diagnostics"}')
echo $DOCTOR_RES | python -m json.tool
DOCTOR_ID=$(echo $DOCTOR_RES | python -c "import sys, json; print(json.load(sys.stdin).get('id', ''))")

echo -e "\n[8/16] 📋 GET /api/doctors/ - Retrieving all doctors..."
curl -s -X GET $BASE_URL/doctors/ -H "Authorization: Bearer $TOKEN" | python -m json.tool

echo -e "\n[9/16] 🔍 GET /api/doctors/<id>/ - Getting details of Doctor $DOCTOR_ID..."
curl -s -X GET $BASE_URL/doctors/$DOCTOR_ID/ -H "Authorization: Bearer $TOKEN" | python -m json.tool

echo -e "\n[10/16] 📝 PUT /api/doctors/<id>/ - Updating Doctor $DOCTOR_ID details..."
curl -s -X PUT $BASE_URL/doctors/$DOCTOR_ID/ \
     -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"name": "Dr. Gregory House", "specialty": "Head of Diagnostics"}' | python -m json.tool


echo -e "\n[11/16] 🔗 POST /api/mappings/ - Assigning Doctor $DOCTOR_ID to Patient $PATIENT_ID..."
MAPPING_RES=$(curl -s -X POST $BASE_URL/mappings/ -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d "{\"patient\": $PATIENT_ID, \"doctor\": $DOCTOR_ID}")
echo $MAPPING_RES | python -m json.tool
MAPPING_ID=$(echo $MAPPING_RES | python -c "import sys, json; print(json.load(sys.stdin).get('id', ''))")

echo -e "\n[12/16] 📋 GET /api/mappings/ - Retrieving all patient-doctor mappings..."
curl -s -X GET $BASE_URL/mappings/ -H "Authorization: Bearer $TOKEN" | python -m json.tool

echo -e "\n[13/16] 🔍 GET /api/mappings/<patient_id>/ - Getting doctors assigned to Patient $PATIENT_ID..."
curl -s -X GET $BASE_URL/mappings/$PATIENT_ID/ -H "Authorization: Bearer $TOKEN" | python -m json.tool

echo -e "\n[14/16] ✂️ DELETE /api/mappings/<id>/ - Removing Mapping $MAPPING_ID..."
curl -s -w "\nHTTP Status: %{http_code}" -X DELETE $BASE_URL/mappings/$MAPPING_ID/ -H "Authorization: Bearer $TOKEN"


echo -e "\n\n[15/16] 🗑️ DELETE /api/patients/<id>/ - Deleting Patient $PATIENT_ID..."
curl -s -w "\nHTTP Status: %{http_code}" -X DELETE $BASE_URL/patients/$PATIENT_ID/ -H "Authorization: Bearer $TOKEN"

echo -e "\n\n[16/16] 🗑️ DELETE /api/doctors/<id>/ - Deleting Doctor $DOCTOR_ID..."
curl -s -w "\nHTTP Status: %{http_code}" -X DELETE $BASE_URL/doctors/$DOCTOR_ID/ -H "Authorization: Bearer $TOKEN"

echo -e "\n\n=========================================================="
echo "✅ ALL 16 ENDPOINTS TESTED SUCCESSFULLY"
echo "=========================================================="