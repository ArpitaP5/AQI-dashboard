import { Component, OnInit } from '@angular/core';
import { PredictionSignalService } from '../../services/prediction-signal.service';

const aqiLevels: Record<string, { color: string; value_of_index: { min: number; max: number } }> = {
  "Good": { color: "#00e400", value_of_index: { min: 0, max: 50 } },
  "Moderate": { color: "#ffff00", value_of_index: { min: 51, max: 100 } },
  "Unhealthy for Sensitive Groups": { color: "#ff7e00", value_of_index: { min: 101, max: 150 } },
  "Unhealthy": { color: "#ff0000", value_of_index: { min: 151, max: 200 } },
  "Very Unhealthy": { color: "#8f3f97", value_of_index: { min: 201, max: 300 } },
  "Hazardous": { color: "#7e0023", value_of_index: { min: 301, max: 500 } }
};

@Component({
  selector: 'app-results',
  standalone: false,
  templateUrl: './results.html',
  styleUrl: './results.scss',
})
export class Results implements OnInit {
  prediction: any = null;
  aqiCategory: string = '';
  aqiColor: string = '#e0e0e0';

  constructor(private predictionSignal: PredictionSignalService) { }



  //ngOnInit() {
  //this.predictionSignal.getPrediction().subscribe((result) => {
  //console.log(`result: ${result.predictions}`);

  //this.prediction = result;
  //this.updateAqiCategoryAndColor();
  //});
  //}

  ngOnInit() {
    this.predictionSignal.getPrediction().subscribe((result) => {
      // Add 's' to predictions and check if it exists
      if (result && result.predictions) {
        this.prediction = result;
        this.updateAqiCategoryAndColor();
      }
    });
  }


  updateAqiCategoryAndColor() {
    const aqi = this.prediction?.predictions?.[0];
    if (typeof aqi !== 'number') {
      this.aqiCategory = '';
      this.aqiColor = '#e0e0e0';
      return;
    }
    for (const [category, info] of Object.entries(aqiLevels)) {
      const min = info.value_of_index.min;
      const max = info.value_of_index.max;
      if (aqi >= min && aqi <= max) {
        this.aqiCategory = category;
        this.aqiColor = info.color;
        return;
      }
    }
    this.aqiCategory = 'Unknown';
    this.aqiColor = '#e0e0e0';
  }
}
