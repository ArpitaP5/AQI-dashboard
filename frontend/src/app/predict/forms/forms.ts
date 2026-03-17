import { Component, OnInit } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { AqiService } from '../../services/aqi-service';
import { PredictionSignalService } from '../../services/prediction-signal.service';
import { AdminService, CityDefault } from '../../admin/admin-service';

interface AqiDefaults {
  [key: string]: {
    aqi_lag_24h: number;
    aqi_lag_168h: number;
    aqi_lag_8760h: number;
    aqi_lag_17520h: number;
    aqi_roll_mean_24h: number;
    aqi_roll_std_24h: number;
    aqi_roll_mean_168h: number;
    aqi_roll_std_168h: number;
    aqi_roll_mean_720h: number;
  };
}

@Component({
  selector: 'app-forms',
  standalone: false,
  templateUrl: './forms.html',
  styleUrl: './forms.scss',
})
export class Forms implements OnInit {
  aqiForm: FormGroup = new FormGroup({});
  locationCodeMap: { [cityName: string]: number } = {};
  locations: string[] = [];
  cityDefaultsMap: AqiDefaults = {};
  meridian = true;

  constructor(
    private fb: FormBuilder,
    private aqiService: AqiService,
    private predictionSignal: PredictionSignalService,
    private adminService: AdminService
  ) { }

  getForm(defaults: any = null) {
    this.aqiForm = this.fb.group({
      date: [this.aqiForm?.get('date')?.value || null, [Validators.required]],
      time: [this.aqiForm?.get('time')?.value || null, [Validators.required]],
      location_code: [this.aqiForm?.get('location_code')?.value || null, [Validators.required]],
      aqi_lag_24h: [defaults?.aqi_lag_24h ?? 185, [Validators.required]],
      aqi_lag_168h: [defaults?.aqi_lag_168h ?? 179.5, [Validators.required]],
      aqi_lag_8760h: [defaults?.aqi_lag_8760h ?? 172.95, [Validators.required]],
      aqi_lag_17520h: [defaults?.aqi_lag_17520h ?? 169.5, [Validators.required]],
      aqi_roll_mean_24h: [defaults?.aqi_roll_mean_24h ?? 180.5, [Validators.required]],
      aqi_roll_std_24h: [defaults?.aqi_roll_std_24h ?? 5.25, [Validators.required]],
      aqi_roll_mean_168h: [defaults?.aqi_roll_mean_168h ?? 175.85, [Validators.required]],
      aqi_roll_std_168h: [defaults?.aqi_roll_std_168h ?? 3.75, [Validators.required]],
      aqi_roll_mean_720h: [defaults?.aqi_roll_mean_720h ?? 190.5, [Validators.required]],
    });
  }

  ngOnInit() {
    this.adminService.getAllCityDefaults().subscribe({
      next: (cities: CityDefault[]) => {
        this.locations = [];
        for (const city of cities) {
          this.locations.push(city.city_name);
          this.cityDefaultsMap[city.city_name] = {
            aqi_lag_24h: city.aqi_lag_24h,
            aqi_lag_168h: city.aqi_lag_168h,
            aqi_lag_8760h: city.aqi_lag_8760h,
            aqi_lag_17520h: city.aqi_lag_17520h,
            aqi_roll_mean_24h: city.aqi_roll_mean_24h,
            aqi_roll_std_24h: city.aqi_roll_std_24h,
            aqi_roll_mean_168h: city.aqi_roll_mean_168h,
            aqi_roll_std_168h: city.aqi_roll_std_168h,
            aqi_roll_mean_720h: city.aqi_roll_mean_720h,
          };
          this.locationCodeMap[city.city_name] = city.city_code;
        }
      }
    });

    this.getForm();
    this.setupLocationChangeHandler();
  }

  setupLocationChangeHandler() {
    this.aqiForm.get('location_code')?.valueChanges.subscribe((loc: string) => {
      const defaults = this.cityDefaultsMap[loc];
      if (loc && defaults) {
        this.getForm(defaults);
        this.aqiForm.get('location_code')?.setValue(loc, { emitEvent: false });
        this.setupLocationChangeHandler();
      }
    });
  }

  onSubmit() {
    if (!this.aqiForm.valid) return;

    const payload = { ...this.aqiForm.value };

    // 1. Correctly map the city name to its numeric code
    const cityName = payload.location_code;
    const numericCode = this.locationCodeMap[cityName];

    if (numericCode === undefined) {
      console.error("Error: Could not find city code for", cityName);
      return;
    }
    payload.location_code = numericCode;

    // 2. Date and Time Processing
    const dateVal = payload.date;
    const timeVal = payload.time;
    let d: Date;

    if (dateVal && typeof dateVal === 'object' && 'year' in dateVal) {
      d = new Date(dateVal.year, dateVal.month - 1, dateVal.day);
    } else {
      d = new Date(dateVal);
    }

    if (timeVal && typeof timeVal === 'object' && 'hour' in timeVal) {
      d.setHours(Number(timeVal.hour || 0), Number(timeVal.minute || 0), Number(timeVal.second || 0));
    }

    // 3. Populate all Schema-required fields
    payload.year = d.getFullYear();
    payload.month = d.getMonth() + 1;
    payload.dayofmonth = d.getDate();
    payload.hour = d.getHours();
    payload.dayofweek = (d.getDay() + 6) % 7; // Monday = 0

    // Day of Year calculation
    const start = new Date(d.getFullYear(), 0, 0);
    const diff = d.getTime() - start.getTime();
    const oneDay = 1000 * 60 * 60 * 24;
    payload.dayofyear = Math.floor(diff / oneDay);

    // Week of Year calculation (Required for your Python Schema)
    const firstDayOfYear = new Date(d.getFullYear(), 0, 1);
    const pastDaysOfYear = (d.getTime() - firstDayOfYear.getTime()) / 86400000;
    payload.weekofyear = Math.ceil((pastDaysOfYear + firstDayOfYear.getDay() + 1) / 7);
    if (payload.weekofyear > 53) payload.weekofyear = 53;

    payload.quarter = Math.floor((payload.month - 1) / 3) + 1;

    // Clean up temporary form values
    delete payload.date;
    delete payload.time;

    console.log("Final Payload Sent to FastAPI:", payload);

    this.aqiService.getPrediction(payload).subscribe({
      next: (response) => {
        console.log("Prediction success!", response);
        this.predictionSignal.setPrediction(response);
      },
      error: (err) => {
        // Detailed error logging to see exactly which field fails
        console.error("FastAPI Error Detail:", err.error.detail);
      }
    });
  }
}
