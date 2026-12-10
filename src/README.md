# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Teacher-only signup and unregister actions
- Public viewing of activities and their participants

## Configure teacher accounts

Teacher credentials are read by the backend from `src/teachers.json`. Copy the
example file and add the usernames and assigned passwords:

```json
{
  "teachers": {
    "teacher1": "replace-with-a-unique-password"
  }
}
```

Keep `src/teachers.json` out of version control; it is ignored by `.gitignore`.
Do not use the example value as a real password. The app does not provide an
account maintenance page. Teacher credentials are kept in memory in the browser
only until the page is reloaded or the teacher logs out.

Use HTTPS when accessing the app over a network because teacher credentials are
sent to the backend for each protected action.

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. Run the application:

   ```
   python app.py
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint                                                          | Description                                                         |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities with their details and current participant count |
| POST   | `/auth/login`                                                      | Validate teacher credentials using HTTP Basic authentication        |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Teacher-only signup for an activity                                 |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Teacher-only unregister from an activity                             |

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

All data is stored in memory, which means data will be reset when the server restarts.
