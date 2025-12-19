import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt


def load_data():
    """Load data from the CSV files referundum/regions/departments."""
    referendum = pd.read_csv('data/referendum.csv', sep=';')
    regions = pd.read_csv('data/regions.csv')
    departments = pd.read_csv('data/departments.csv')

    return referendum, regions, departments


def merge_regions_and_departments(regions, departments):
    """Merge regions and departments in one DataFrame.
    The columns in the final DataFrame should be:
    ['code_reg', 'name_reg', 'code_dep', 'name_dep']
    """
    df = pd.merge(
        regions,
        departments,
        left_on='code',
        right_on='region_code'
    )

    df = df.rename(columns={
        'code_x': 'code_reg',
        'name_x': 'name_reg',
        'code_y': 'code_dep',
        'name_y': 'name_dep'
    })

    return df[['code_reg', 'name_reg', 'code_dep', 'name_dep']]


def merge_referendum_and_areas(referendum, regions_and_departments):
    """Merge referendum and regions_and_departments in one DataFrame.

    You can drop the lines relative to DOM-TOM-COM departments, and the
    french living abroad, which all have a code that contains `Z`.
    """
    referendum['Department code'] = (
        referendum['Department code'].astype(str).str.zfill(2)
    )
    regions_and_departments['code_dep'] = (
        regions_and_departments['code_dep'].astype(str).str.zfill(2)
    )

    df = pd.merge(
        referendum,
        regions_and_departments,
        left_on='Department code',
        right_on='code_dep'
    )
    # Filter out entries containing 'Z'
    df = df[~df['code_dep'].str.contains('Z', na=False)]
    return df


def compute_referendum_result_by_regions(referendum_and_areas):
    """Return a table with the absolute count for each region.

    The return DataFrame should be indexed by `code_reg` and have columns:
    ['name_reg', 'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B']
    """
    columns_to_sum = [
        'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B'
    ]
    result = referendum_and_areas.groupby(
        ['code_reg', 'name_reg']
    )[columns_to_sum].sum()
    result = result.reset_index(level='name_reg')

    return result


def plot_referendum_map(referendum_result_by_regions):
    """Plot a map with the results from the referendum.

    * Load the geographic data with geopandas from `regions.geojson`.
    * Merge these info into `referendum_result_by_regions`.
    * Use the method `GeoDataFrame.plot` to display the result map.
    * Return a gpd.GeoDataFrame with a column 'ratio' containing the results.
    """
    geo_df = gpd.read_file('data/regions.geojson')
    merged = geo_df.merge(
        referendum_result_by_regions,
        left_on='code',
        right_index=True
    )
    merged['ratio'] = (
        merged['Choice A'] / (merged['Choice A'] + merged['Choice B'])
    )

    fig, ax = plt.subplots(1, 1, figsize=(12, 8))
    merged.plot(
        column='ratio',
        ax=ax,
        legend=True,
        cmap='coolwarm',
        legend_kwds={
            'label': "Rate of Choice A",
            'orientation': "horizontal"
        }
    )

    ax.set_title('Referendum Results: Choice A by Region', fontsize=15)
    ax.axis('off')

    return merged


if __name__ == "__main__":

    referendum, df_reg, df_dep = load_data()
    regions_and_departments = merge_regions_and_departments(
        df_reg, df_dep
    )
    referendum_and_areas = merge_referendum_and_areas(
        referendum, regions_and_departments
    )
    referendum_results = compute_referendum_result_by_regions(
        referendum_and_areas
    )
    print(referendum_results)

    plot_referendum_map(referendum_results)
    plt.show()
