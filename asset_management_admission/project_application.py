import pandas as pd

class ProjectApplication:
    """
    处理项目申请和初步筛选的类。
    """

    def __init__(self, project_data_path):
        """
        初始化时加载项目申请数据。

        :param project_data_path: 项目申请数据文件的路径 (Excel 或 CSV)。
        """
        self.project_data = self.load_project_data(project_data_path)

    def load_project_data(self, file_path):
        """
        从 Excel 或 CSV 文件中加载项目数据。
        """
        if file_path.endswith('.csv'):
            return pd.read_csv(file_path)
        elif file_path.endswith(('.xls', '.xlsx')):
            return pd.read_excel(file_path)
        else:
            raise ValueError("不支持的文件格式，请提供 .csv 或 .xlsx 文件。")

    def preliminary_screening(self, screening_criteria):
        """
        根据设定的标准对项目进行初步筛选。

        :param screening_criteria: 一个包含筛选条件的字典。
                                 例如: {'min_investment': 1000000, 'max_risk_level': 'High'}
        :return: 通过筛选的项目列表。
        """
        # 这是一个筛选逻辑的简单示例，您可以根据实际需求进行扩展
        screened_projects = self.project_data.copy()

        if 'min_investment' in screening_criteria:
            screened_projects = screened_projects[screened_projects['InvestmentAmount'] >= screening_criteria['min_investment']]

        # 可以在这里添加更多的筛选条件
        # ...

        return screened_projects

if __name__ == '__main__':
    # 示例用法
    # 假设我们有一个名为 'project_applications.xlsx' 的文件
    # 为了运行此示例，您需要创建一个包含 'InvestmentAmount' 列的 'project_applications.xlsx' 文件
    
    # 创建一个示例 DataFrame 并保存为 Excel 文件
    example_data = {
        'ProjectName': ['Project A', 'Project B', 'Project C', 'Project D'],
        'InvestmentAmount': [500000, 1200000, 800000, 1500000],
        'Industry': ['Tech', 'Health', 'Finance', 'Tech']
    }
    example_df = pd.DataFrame(example_data)
    example_df.to_excel("project_applications.xlsx", index=False)
    
    try:
        application_handler = ProjectApplication('project_applications.xlsx')
        
        # 定义筛选标准
        criteria = {
            'min_investment': 1000000
        }
        
        # 执行初步筛选
        passed_projects = application_handler.preliminary_screening(criteria)
        
        print("通过初步筛选的项目:")
        print(passed_projects)

    except FileNotFoundError:
        print("错误: 'project_applications.xlsx' 文件未找到。请先创建该文件。")
    except Exception as e:
        print(f"发生错误: {e}")
