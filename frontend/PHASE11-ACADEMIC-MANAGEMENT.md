# Phase 11 — Academic Management

Implemented the academic module on top of the Phase 10 TypeScript frontend.

## Resources
- Departments
- Academic Years
- Terms
- Classrooms
- Classes
- Sections
- Subject Categories
- Subjects
- Teacher Subject Assignments
- Class Teacher Assignments
- Student Enrollments
- Student Promotions
- Timetables

## Behavior
- Real Django API CRUD operations
- Search and pagination
- Permission-aware management actions
- Create/edit modal forms
- Delete confirmation
- Loading, empty, error and success states
- Academic-year `set_current` action
- Student-promotion `apply` action
- No fabricated API endpoints

The API service layer and action methods remain in `src/api/services/academicApi.ts` and use the endpoints already established in Phase 3.
