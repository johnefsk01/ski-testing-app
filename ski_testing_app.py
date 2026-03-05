import psycopg2
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

# ----------------------------
# Database connection
# ----------------------------
def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="skitest_db",
        user="postgres",
        port=5432
    )


# Home page - show all skis and tests

@app.route('/')
def index():
    skis = get_skis()
    tests=get_tests()
    return render_template("index.html", skis=skis, tests=tests)

def get_tests():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""SELECT Tests.test_id, Tests.test_date, Tests.location, Tests.air_temperature, Snow_types.name, Skis.internal_id
    FROM Tests
    JOIN Test_results ON Tests.test_id=Test_results.test_id
    JOIN Snow_types ON Tests.snow_type_id = Snow_types.snow_type_id
    JOIN Skis ON Test_results.ski_id=Skis.ski_id
    WHERE Test_results.rank_position = 1 ORDER BY Tests.test_date DESC;""")
    tests = cur.fetchall()
    cur.close()
    conn.close()
    return tests

def get_skis():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT ski_id, internal_id, name, grind FROM skis ORDER BY ski_id DESC;")
    skis = cur.fetchall()
    cur.close()
    conn.close()
    return skis



# Add ski

@app.route('/add_ski', methods=['POST'])
def add_ski():
    internal_id = request.form['internal_id']
    name = request.form['name']
    grind = request.form['grind']

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO Skis (internal_id, name, grind) VALUES (%s, %s, %s);",
        (internal_id, name, grind)
    )

    conn.commit()
    cur.close()
    conn.close()

    return redirect('/')

#Edit Ski - page
@app.route('/edit_ski/<int:ski_id>')
def edit_ski(ski_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT ski_id, internal_id, name, grind FROM Skis WHERE ski_id = %s;",
        (ski_id,)
    )

    ski = cur.fetchone()

    cur.close()
    conn.close()

    return render_template("edit_ski.html", ski=ski)


# Update ski

@app.route('/update_ski/<int:ski_id>', methods=['POST'])

def update_ski(ski_id):
    internal_id = request.form['internal_id']
    name = request.form['name']
    grind = request.form['grind']

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "UPDATE Skis SET internal_id=%s, name=%s, grind=%s WHERE ski_id=%s;",
        (internal_id, name, grind, ski_id)
    )

    conn.commit()
    cur.close()
    conn.close()

    return redirect('/')


# Delete ski
@app.route('/delete_ski/<int:ski_id>')
def delete_ski(ski_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM Skis WHERE ski_id = %s;", (ski_id,))
    conn.commit()

    cur.close()
    conn.close()

    return redirect('/')


# Add ski test page
@app.route('/new_test')
def new_test():
    skis = get_skis()
    return render_template("Add_test.html", skis=skis)

#Add Ski test
@app.route('/add_test', methods=['POST'])
def add_test():
    conn = get_connection()
    cur = conn.cursor()
    test_id = add_test_data(cur)
    ski_id = request.form.getlist('ski_id')
    add_test_results(cur, test_id, ski_id)
    conn.commit()
    cur.close()
    conn.close()

    return redirect('/')

#Add test conditions
def add_test_data(cur):
    # Read Test data
    name = request.form['name']
    test_date = request.form['test_date']
    location = request.form['location']
    air_temperature = request.form['air_temperature']
    snow_temperature = request.form.get('snow_temperature') or None
    air_humidity = request.form.get('air_humidity') or None
    snow_humidity = request.form.get('snow_humidity') or None
    snow_type_id= request.form.get('snow_type_id') or None

    cur.execute(
        """INSERT INTO Tests(test_name, test_date, location, air_temperature, snow_temperature, air_humidity, 
        snow_humidity, snow_type_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING test_id;""",
        (name, test_date, location, air_temperature, snow_temperature, air_humidity, snow_humidity, snow_type_id)
    )
    return cur.fetchone()[0]

#Add Test Results/ranking
def add_test_results(cur, test_id, ski_id):
    # Read Result data
    for ski in ski_id:
        rank = request.form[f"rank_{ski}"]
        cur.execute(
        """INSERT INTO Test_results(test_id, ski_id, rank_position)
        VALUES (%s, %s, %s)""",
        (test_id, ski, rank)
    )


#Delete Test
@app.route('/delete_test/<int:test_id>')
def delete_test(test_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM Tests WHERE test_id = %s;", (test_id,))
    conn.commit()

    cur.close()
    conn.close()

    return redirect('/')

#Shoe test details
@app.route('/test_details/<int:test_id>')
def test_details(test_id):
    test,results = get_test_data(test_id)
    return render_template("test_details.html", test=test, results=results)

def get_test_data(test_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""SELECT Tests.test_id, Tests.test_name, Tests.test_date, Tests.location, Tests.air_temperature, 
    Tests.snow_temperature, Tests.air_humidity, Tests.snow_humidity, Tests.Snow_type_id, Snow_types.name FROM Tests 
    JOIN Snow_types ON Tests.snow_type_id = Snow_types.snow_type_id WHERE Tests.test_id = %s; """, (test_id,))
    test = cur.fetchone()

    cur.execute("""SELECT Skis.ski_id, Skis.internal_id, Skis.name, Skis.grind, Test_results.rank_position FROM Test_results
        JOIN Skis ON Skis.ski_id = Test_results.ski_id WHERE Test_results.test_id = %s
        ORDER BY Test_results.rank_position;
    """, (test_id,))

    results = cur.fetchall()

    cur.close()
    conn.close()

    return test, results

#Edit Test page
@app.route('/edit_test/<int:test_id>')
def edit_test(test_id):
    test,results = get_test_data(test_id)
    skis = get_skis()
    return render_template("Edit_test.html", test=test, results=results, skis=skis)

#Get skis used in test for edit page
def get_test_skis(cur, test_id):
    cur.execute("""SELECT ski_id FROM Test_results WHERE Test_results.test_id = %s;""", (test_id,))
    skis = cur.fetchall()
    return skis

#Delete test results that is uncheckecked in edit page
def delete_test_results(cur,test_id, ski_id):
    cur.execute("""DELETE FROM Test_results WHERE test_id = %s AND ski_id= %s;""", (test_id, ski_id))

#Add test results that are checked in edit page
def add_test_result(cur, test_id, ski_id, rank):
    cur.execute("""INSERT INTO Test_results(test_id, ski_id, rank_position) VALUES(%s, %s,%s);""",
                (test_id, ski_id, rank)

                )


@app.route('/update_test_data/<int:test_id>', methods=['POST'])
def update_test_data(test_id):
    conn = get_connection()
    cur = conn.cursor()
    update_test_conditions(cur, test_id)
    update_test_skis(cur, test_id)
    conn.commit()
    cur.close()
    conn.close()
    return redirect('/')

    # Read Test data
def update_test_conditions(cur, test_id):
        name = request.form['name']
        test_date = request.form['test_date']
        location = request.form['location']
        air_temperature = request.form['air_temperature']
        snow_temperature = request.form.get('snow_temperature') or None
        air_humidity = request.form.get('air_humidity') or None
        snow_humidity = request.form.get('snow_humidity') or None
        snow_type_id= request.form['snow_type_id']
        cur.execute(
            """UPDATE Tests SET test_name=%s, test_date=%s, location=%s, air_temperature=%s, snow_temperature=%s, air_humidity=%s, 
            snow_humidity=%s, snow_type_id=%s WHERE test_id=%s """,
            (name, test_date, location, air_temperature, snow_temperature, air_humidity, snow_humidity, snow_type_id, test_id)
        )


def update_test_skis(cur, test_id):
    existing_skis=get_test_skis(cur, test_id)
    existing = set()
    for row in existing_skis:
        existing.add(row[0])

    checked_skis=request.form.getlist('ski_id')
    checked = set(map(int, checked_skis))

    delete = existing - checked
    added =  checked - existing
    for ski in delete:
        delete_test_results(cur, test_id, ski)

    for ski in added:
        rank = request.form[f"rank_{ski}"]
        add_test_result(cur, test_id, ski, rank)

    for ski in checked:
        rank = request.form[f"rank_{ski}"]
        cur.execute(
            """UPDATE Test_results SET rank_position=%s WHERE test_id=%s AND ski_id=%s """,
            (rank, test_id, ski)
        )



# ----------------------------
# Run server
# ----------------------------
if __name__ == '__main__':
    app.run(debug=True, port=5001)