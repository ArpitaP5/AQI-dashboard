import { Component } from '@angular/core';
import { HttpClient } from '@angular/common/http';

@Component({
  selector: 'app-about',
  standalone: false,
  templateUrl: './about.html',
  styleUrl: './about.scss',
})
export class About {
  userName: string = '';
  userFeedback: string = '';

  constructor(private http: HttpClient) { }

  submitFeedback() {
    const payload = {
      name: this.userName,
      feedback: this.userFeedback
    };

    this.http.post('http://localhost:8000/feedback', payload).subscribe({
      next: (response) => {
        console.log('Feedback submitted successfully:', response);
        // Clear the form fields
        this.userName = '';
        this.userFeedback = '';
      },
      error: (error) => {
        console.error('Error submitting feedback:', error);
      }
    });

  }
}
