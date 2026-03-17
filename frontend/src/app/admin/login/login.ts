import { Component } from '@angular/core';
import { FormBuilder, Validators, ReactiveFormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { Client } from '../client';

@Component({
  selector: 'app-login',
  standalone: false,
  templateUrl: './login.html',
  styleUrl: './login.scss',
})
export class Login {
  form: any;
  loading = false;
  error: string | null = null;

  constructor(private fb: FormBuilder, private client: Client, private router: Router) {
    this.form = this.fb.group({
      username: ['', Validators.required],
      password: ['', Validators.required],
    });
  }

  submit() {
    if (this.form.invalid) return;
    this.loading = true;
    this.error = null;
    const payload = this.form.value;
    // Use Client service for HTTP call and token storage
    this.client.login(payload).subscribe({
      next: (res) => {
        if (res && res.access_token) {
          this.router.navigate(['/admin/dashboard']);
        } else {
          this.error = 'Invalid response from server';
        }
        this.loading = false;
      },
      error: (err) => {
        this.error = err?.error?.detail || 'Login failed';
        this.loading = false;
      },
    });
  }
}
