import { Component, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { AdminService, CityDefault } from '../admin-service';
import { Client } from '../client';
import { Router } from '@angular/router';

@Component({
  selector: 'app-add-city',
  standalone: false,
  templateUrl: './add-city.html',
  styleUrl: './add-city.scss',
})
export class AddCity implements OnInit {
  cityForm!: FormGroup;
  cities: CityDefault[] = [];
  loading = false;
  message: string | null = null;
  error: string | null = null;
  editingCity: string | null = null; // city_name being edited, null = add mode

  constructor(
    private fb: FormBuilder,
    private adminService: AdminService,
    private client: Client,
    private router: Router,
  ) {}

  ngOnInit(): void {
    if (!this.client.isLoggedIn() || !this.client.isAdmin()) {
      this.router.navigate(['/admin/login']);
      return;
    }
    this.initForm();
    this.loadCities();
  }

  initForm(defaults?: Partial<CityDefault>): void {
    this.cityForm = this.fb.group({
      city_name: [defaults?.city_name ?? '', [Validators.required, Validators.minLength(1)]],
      city_code: [defaults?.city_code ?? '', [Validators.required, Validators.minLength(1)]],
      aqi_lag_24h: [defaults?.aqi_lag_24h ?? 0, Validators.required],
      aqi_lag_168h: [defaults?.aqi_lag_168h ?? 0, Validators.required],
      aqi_lag_8760h: [defaults?.aqi_lag_8760h ?? 0, Validators.required],
      aqi_lag_17520h: [defaults?.aqi_lag_17520h ?? 0, Validators.required],
      aqi_roll_mean_24h: [defaults?.aqi_roll_mean_24h ?? 0, Validators.required],
      aqi_roll_std_24h: [defaults?.aqi_roll_std_24h ?? 0, Validators.required],
      aqi_roll_mean_168h: [defaults?.aqi_roll_mean_168h ?? 0, Validators.required],
      aqi_roll_std_168h: [defaults?.aqi_roll_std_168h ?? 0, Validators.required],
      aqi_roll_mean_720h: [defaults?.aqi_roll_mean_720h ?? 0, Validators.required],
    });
  }

  loadCities(): void {
    this.adminService.getAllCityDefaults().subscribe({
      next: (data) => {
        console.log(`List fo cities loaded: ${JSON.stringify(data)}`);
        
        this.cities = data
      },
      error: (err) => (this.error = 'Failed to load cities'),
    });
  }

  onSubmit(): void {
    if (this.cityForm.invalid) return;
    this.loading = true;
    this.message = null;
    this.error = null;

    const payload: CityDefault = this.cityForm.value;

    if (this.editingCity) {
      // Update mode
      this.adminService.updateCityDefault(this.editingCity, payload).subscribe({
        next: () => {
          this.message = `City '${this.editingCity}' updated successfully`;
          this.editingCity = null;
          this.initForm();
          this.loadCities();
          this.loading = false;
        },
        error: (err) => {
          this.error = err?.error?.detail || 'Update failed';
          this.loading = false;
        },
      });
    } else {
      // Add mode
      this.adminService.addCityDefault(payload).subscribe({
        next: (city) => {
          this.message = `City '${city.city_name}' added successfully`;
          this.initForm();
          this.loadCities();
          this.loading = false;
        },
        error: (err) => {
          this.error = err?.error?.detail || 'Add failed';
          this.loading = false;
        },
      });
    }
  }

  editCity(city: CityDefault): void {
    this.editingCity = city.city_name;
    this.initForm(city);
    this.message = null;
    this.error = null;
  }

  cancelEdit(): void {
    this.editingCity = null;
    this.initForm();
    this.message = null;
    this.error = null;
  }

  deleteCity(cityName: string): void {
    if (!confirm(`Delete city '${cityName}'?`)) return;
    this.adminService.deleteCityDefault(cityName).subscribe({
      next: () => {
        this.message = `City '${cityName}' deleted`;
        this.loadCities();
      },
      error: (err) => (this.error = err?.error?.detail || 'Delete failed'),
    });
  }

  logout(): void {
    this.client.logout().subscribe({
      next: () => this.router.navigate(['/admin/login']),
      error: () => {
        sessionStorage.clear();
        this.router.navigate(['/admin/login']);
      },
    });
  }
}
